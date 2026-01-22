import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from .models import Match, MatchEvent
import logging

logger = logging.getLogger(__name__)


class LiveScoreConsumer(AsyncWebsocketConsumer):
    """
    WebSocket consumer for real-time live score updates
    """

    def __init__(self, *args, **kwargs):
        super().__init__(args, kwargs)
        self.room_group_name = 'live_scores'

    async def connect(self):

        # Join room group
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )

        await self.accept()
        logger.info(f"WebSocket connected: {self.channel_name}")

        # Send initial data
        await self.send_initial_data()

    async def disconnect(self, close_code):
        # Leave room group
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )
        logger.info(f"WebSocket disconnected: {self.channel_name}")

    async def receive(self, text_data):
        """Handle incoming WebSocket messages"""
        try:
            data = json.loads(text_data)
            action = data.get('action')

            if action == 'subscribe_match':
                match_id = data.get('match_id')
                await self.subscribe_to_match(match_id)

            elif action == 'unsubscribe_match':
                match_id = data.get('match_id')
                await self.unsubscribe_from_match(match_id)

        except json.JSONDecodeError:
            logger.error("Invalid JSON received")

    async def send_initial_data(self):
        """Send initial live scores data"""
        live_matches = await self.get_live_matches()
        await self.send(text_data=json.dumps({
            'type': 'initial_data',
            'matches': live_matches
        }))

    async def score_update(self, event):
        """Send score update to WebSocket"""
        await self.send(text_data=json.dumps({
            'type': 'score_update',
            'match_id': event['match_id'],
            'home_score': event['home_score'],
            'away_score': event['away_score'],
            'minute': event.get('minute'),
            'status': event.get('status'),
        }))

    async def match_event(self, event):
        """Send match event (goal, card, etc.) to WebSocket"""
        await self.send(text_data=json.dumps({
            'type': 'match_event',
            'match_id': event['match_id'],
            'event_type': event['event_type'],
            'player': event['player'],
            'team': event['team'],
            'minute': event['minute'],
            'detail': event.get('detail', ''),
        }))

    async def commentary_update(self, event):
        """Send commentary update to WebSocket"""
        await self.send(text_data=json.dumps({
            'type': 'commentary',
            'match_id': event['match_id'],
            'minute': event['minute'],
            'text': event['text'],
        }))

    @database_sync_to_async
    def get_live_matches(self):
        """Fetch live matches from database"""
        matches = Match.objects.filter(
            status__in=['live', 'first_half', 'second_half', 'halftime']
        ).select_related('home_team', 'away_team', 'tournament')

        return [{
            'id': match.id,
            'home_team': match.home_team.name,
            'away_team': match.away_team.name,
            'home_score': match.home_score,
            'away_score': match.away_score,
            'minute': match.minute,
            'status': match.status,
            'tournament': match.tournament.name,
        } for match in matches]

    async def subscribe_to_match(self, match_id):
        """Subscribe to specific match updates"""
        group_name = f'match_{match_id}'
        await self.channel_layer.group_add(group_name, self.channel_name)
        logger.info(f"Subscribed to match {match_id}")

    async def unsubscribe_from_match(self, match_id):
        """Unsubscribe from specific match updates"""
        group_name = f'match_{match_id}'
        await self.channel_layer.group_discard(group_name, self.channel_name)
        logger.info(f"Unsubscribed from match {match_id}")


class MatchDetailConsumer(AsyncWebsocketConsumer):
    """
    WebSocket consumer for detailed match updates
    """

    def __init__(self, *args, **kwargs):
        super().__init__(args, kwargs)
        self.room_group_name = f'match_{self.match_id}'
        self.match_id = self.scope['url_route']['kwargs']['match_id']

    async def connect(self):

        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )

        await self.accept()

        # Send initial match data
        await self.send_match_data()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )

    async def send_match_data(self):
        """Send complete match data including events and commentary"""
        match_data = await self.get_match_data()
        await self.send(text_data=json.dumps({
            'type': 'match_data',
            'data': match_data
        }))

    @database_sync_to_async
    def get_match_data(self):
        """Fetch complete match data"""
        try:
            match = Match.objects.select_related(
                'home_team', 'away_team', 'tournament'
            ).get(id=self.match_id)

            events = list(match.events.select_related('team').values(
                'event_type', 'player', 'minute', 'team__name', 'detail'
            ))

            commentaries = list(match.commentaries.values(
                'minute', 'text', 'created_at'
            ).order_by('-minute')[:20])

            return {
                'match': {
                    'id': match.id,
                    'home_team': match.home_team.name,
                    'away_team': match.away_team.name,
                    'home_score': match.home_score,
                    'away_score': match.away_score,
                    'minute': match.minute,
                    'status': match.status,
                    'tournament': match.tournament.name,
                    'venue': match.venue,
                },
                'events': events,
                'commentaries': commentaries,
            }
        except Match.DoesNotExist:
            return None

    async def match_update(self, event):
        """Handle match updates"""
        await self.send(text_data=json.dumps(event))
