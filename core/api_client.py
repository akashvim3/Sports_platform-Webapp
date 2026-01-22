import requests
from django.conf import settings
from django.core.cache import cache
import logging

logger = logging.getLogger(__name__)


class SportsAPIClient:
    """
    Client for interacting with Sports API (API-Sports.io)
    Handles rate limiting, caching, and error handling
    """

    def __init__(self):
        self.base_url = settings.SPORTS_API_BASE_URL
        self.api_key = settings.SPORTS_API_KEY
        self.api_host = settings.SPORTS_API_HOST
        self.headers = {
            'x-rapid-key': self.api_key,
            'x-rapid-host': self.api_host
        }

    def _make_request(self, endpoint, params=None, cache_time=60):
        """Make API request with caching and error handling"""
        cache_key = f"sports_api:{endpoint}:{str(params)}"
        cached_data = cache.get(cache_key)

        if cached_data:
            return cached_data

        try:
            url = f"{self.base_url}/{endpoint}"
            response = requests.get(url, headers=self.headers, params=params, timeout=10)
            response.raise_for_status()

            data = response.json()

            # Cache successful responses
            if data.get('response'):
                cache.set(cache_key, data, cache_time)

            return data

        except requests.exceptions.RequestException as e:
            logger.error(f"API request failed: {e}")
            return None

    def get_live_matches(self, sport='football'):
        """Fetch live matches"""
        return self._make_request('fixtures', {'live': 'all'}, cache_time=15)

    def get_match_details(self, match_id):
        """Fetch detailed match information"""
        return self._make_request('fixtures', {'id': match_id}, cache_time=15)

    def get_match_events(self, match_id):
        """Fetch match events (goals, cards, substitutions)"""
        return self._make_request('fixtures/events', {'fixture': match_id}, cache_time=15)

    def get_fixtures(self, date=None, league=None):
        """Fetch upcoming fixtures"""
        params = {}
        if date:
            params['date'] = date
        if league:
            params['league'] = league
        return self._make_request('fixtures', params, cache_time=300)

    def get_standings(self, league_id, season):
        """Fetch league standings"""
        params = {'league': league_id, 'season': season}
        return self._make_request('standings', params, cache_time=600)

    def get_tournaments(self):
        """Fetch available tournaments/leagues"""
        return self._make_request('leagues', cache_time=86400)

    def get_team_info(self, team_id):
        """Fetch team information"""
        return self._make_request('teams', {'id': team_id}, cache_time=86400)


class CommentaryGenerator:
    """
    AI-powered commentary generator using OpenAI
    """

    def __init__(self):
        self.api_key = settings.OPENAI_API_KEY

    def generate_commentary(self, match, event):
        """Generate commentary for a match event"""
        try:
            import openai
            openai.api_key = self.api_key

            prompt = self._create_prompt(match, event)

            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system",
                     "content": "You are an experienced sports commentator providing exciting live commentary."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=150,
                temperature=0.7
            )

            commentary = response.choices[0].message.content.strip()
            return commentary

        except Exception as e:
            logger.error(f"Commentary generation failed: {e}")
            return self._fallback_commentary(event)

    @staticmethod
    def _create_prompt(match, event):
        """Create prompt for AI commentary"""
        home_team = match.home_team.name
        away_team = match.away_team.name
        score = f"{match.home_score}-{match.away_score}"

        prompt = f"""Generate exciting live sports commentary for this event:

Match: {home_team} vs {away_team}
Current Score: {score}
Event Type: {event.event_type}
Player: {event.player}
Minute: {event.minute}'
Team: {event.team.name}

Provide 2-3 sentences of engaging commentary."""

        return prompt

    @staticmethod
    def _fallback_commentary(event):
        """Fallback commentary when AI fails"""
        templates = {
            'goal': f"GOAL! {event.player} scores for {event.team.name} in the {event.minute}' minute!",
            'yellow_card': f"Yellow card shown to {event.player} of {event.team.name} at {event.minute}'",
            'red_card': f"RED CARD! {event.player} from {event.team.name} is sent off at {event.minute}'!",
            'substitution': f"Substitution for {event.team.name}: {event.player} at {event.minute}'",
        }
        return templates.get(event.event_type, f"{event.event_type} - {event.player} at {event.minute}'")
