from celery import shared_task
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync
from django.utils import timezone
from datetime import datetime, timedelta
from .models import Match, MatchEvent, Commentary, Tournament, Team, Standing
from .api_client import SportsAPIClient, CommentaryGenerator
import logging

logger = logging.getLogger(__name__)


@shared_task
def fetch_live_scores():
    """
    Fetch live scores from API and update database
    Runs every 15 seconds during live matches
    """
    api_client = SportsAPIClient()
    channel_layer = get_channel_layer()

    try:
        # Get live matches from API
        response = api_client.get_live_matches()

        if not response or 'response' not in response:
            return

        live_matches = response['response']

        for match_data in live_matches:
            try:
                update_match_from_api(match_data, channel_layer)
            except Exception as e:
                logger.error(f"Error updating match: {e}")

        logger.info(f"Updated {len(live_matches)} live matches")

    except Exception as e:
        logger.error(f"Error fetching live scores: {e}")


def update_match_from_api(match_data, channel_layer):
    """Update match data from API response"""
    fixture = match_data.get('fixture', {})
    teams = match_data.get('teams', {})
    goals = match_data.get('goals', {})
    score = match_data.get('score', {})

    api_id = str(fixture.get('id'))

    try:
        match = Match.objects.get(api_id=api_id)

        # Update scores
        home_score = goals.get('home', 0) or 0
        away_score = goals.get('away', 0) or 0

        score_changed = (match.home_score != home_score or
                         match.away_score != away_score)

        match.home_score = home_score
        match.away_score = away_score
        match.status = map_api_status(fixture.get('status', {}).get('short'))
        match.minute = fixture.get('status', {}).get('elapsed')
        match.save()

        # Broadcast score update via WebSocket
        if score_changed:
            async_to_sync(channel_layer.group_send)(
                'live_scores',
                {
                    'type': 'score_update',
                    'match_id': match.id,
                    'home_score': home_score,
                    'away_score': away_score,
                    'minute': match.minute,
                    'status': match.status,
                }
            )

        # Fetch and process match events
        fetch_match_events.delay(match.id, api_id)

    except Match.DoesNotExist:
        logger.warning(f"Match with API ID {api_id} not found in database")


@shared_task
def fetch_match_events(match_id, api_match_id):
    """Fetch match events (goals, cards, etc.)"""
    api_client = SportsAPIClient()
    commentary_gen = CommentaryGenerator()
    channel_layer = get_channel_layer()

    try:
        match = Match.objects.get(id=match_id)
        response = api_client.get_match_events(api_match_id)

        if not response or 'response' not in response:
            return

        events = response['response']

        for event_data in events:
            process_match_event(match, event_data, commentary_gen, channel_layer)

    except Match.DoesNotExist:
        logger.error(f"Match {match_id} not found")
    except Exception as e:
        logger.error(f"Error fetching match events: {e}")


def process_match_event(match, event_data, commentary_gen, channel_layer):
    """Process and save match event"""
    event_type = map_event_type(event_data.get('type'))
    minute = event_data.get('time', {}).get('elapsed', 0)
    player_name = event_data.get('player', {}).get('name', 'Unknown')
    team_name = event_data.get('team', {}).get('name')
    detail = event_data.get('detail', '')

    try:
        team = Team.objects.get(name=team_name)

        # Check if event already exists
        existing_event = MatchEvent.objects.filter(
            match=match,
            minute=minute,
            player=player_name,
            event_type=event_type
        ).first()

        if not existing_event:
            # Create new event
            event = MatchEvent.objects.create(
                match=match,
                team=team,
                player=player_name,
                event_type=event_type,
                minute=minute,
                detail=detail
            )

            # Generate AI commentary
            commentary_text = commentary_gen.generate_commentary(match, event)
            Commentary.objects.create(
                match=match,
                minute=minute,
                text=commentary_text
            )

            # Broadcast event via WebSocket
            async_to_sync(channel_layer.group_send)(
                f'match_{match.id}',
                {
                    'type': 'match_event',
                    'match_id': match.id,
                    'event_type': event_type,
                    'player': player_name,
                    'team': team.name,
                    'minute': minute,
                    'detail': detail,
                }
            )

            # Broadcast commentary
            async_to_sync(channel_layer.group_send)(
                f'match_{match.id}',
                {
                    'type': 'commentary_update',
                    'match_id': match.id,
                    'minute': minute,
                    'text': commentary_text,
                }
            )

    except Team.DoesNotExist:
        logger.warning(f"Team {team_name} not found")


@shared_task
def fetch_fixtures():
    """Fetch upcoming fixtures"""
    api_client = SportsAPIClient()

    try:
        # Fetch fixtures for next 7 days
        for days_ahead in range(7):
            date = (timezone.now() + timedelta(days=days_ahead)).strftime('%Y-%m-%d')
            response = api_client.get_fixtures(date=date)

            if response and 'response' in response:
                for fixture_data in response['response']:
                    save_fixture_from_api(fixture_data)

        logger.info("Fixtures updated successfully")

    except Exception as e:
        logger.error(f"Error fetching fixtures: {e}")


def save_fixture_from_api(fixture_data):
    """Save fixture from API data"""
    # Implementation for saving fixtures
    pass


@shared_task
def update_standings():
    """Update tournament standings"""
    # Implementation for updating standings
    pass


def map_api_status(api_status):
    """Map API status to internal status"""
    status_mapping = {
        'TBD': 'scheduled',
        'NS': 'scheduled',
        '1H': 'first_half',
        'HT': 'halftime',
        '2H': 'second_half',
        'ET': 'second_half',
        'P': 'live',
        'FT': 'finished',
        'AET': 'finished',
        'PEN': 'finished',
        'PST': 'postponed',
        'CAN': 'cancelled',
    }
    return status_mapping.get(api_status, 'scheduled')


def map_event_type(api_event_type):
    """Map API event type to internal event type"""
    event_mapping = {
        'Goal': 'goal',
        'Card': 'yellow_card',
        'subst': 'substitution',
        'Var': 'var',
    }
    return event_mapping.get(api_event_type, 'goal')
