import openai
from django.conf import settings
from core.models import Match, Tournament, Team
from django.utils import timezone
import logging

logger = logging.getLogger(__name__)


class SportsAssistant:
    """
    AI-powered sports assistant chatbot
    """

    def __init__(self):
        openai.api_key = settings.OPENAI_API_KEY
        self.conversation_history = []

    def get_response(self, user_message, session_id):
        """Get chatbot response"""
        try:
            # Check for specific queries first
            context = self._get_sports_context(user_message)

            # Build conversation with context
            messages = [
                {"role": "system", "content": self._get_system_prompt()},
            ]

            if context:
                messages.append({"role": "system", "content": f"Context: {context}"})

            messages.extend(self.conversation_history[-6:])  # Last 3 exchanges
            messages.append({"role": "user", "content": user_message})

            # Get AI response
            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=messages,
                max_tokens=300,
                temperature=0.7
            )

            bot_response = response.choices[0].message.content.strip()

            # Update conversation history
            self.conversation_history.append({"role": "user", "content": user_message})
            self.conversation_history.append({"role": "assistant", "content": bot_response})

            return bot_response

        except Exception as e:
            logger.error(f"Chatbot error: {e}")
            return "I'm having trouble right now. Please try again!"

    @staticmethod
    def _get_system_prompt():
        """Get system prompt for the chatbot"""
        return """You are a helpful sports assistant for a live sports scores platform. 
You help users with:
- Finding live scores and match information
- Tournament details and standings
- Team information
- Fixture schedules
- Sports statistics and facts

Be friendly, concise, and informative. If you don't have specific information,
suggest where users can find it on the website."""

    @staticmethod
    def _get_sports_context(message):
        """Extract sports context from database based on user query"""
        message_lower = message.lower()
        context_parts = []

        # Check for live matches query
        if any(word in message_lower for word in ['live', 'playing', 'now', 'current']):
            live_matches = Match.objects.filter(
                status__in=['live', 'first_half', 'second_half']
            ).select_related('home_team', 'away_team')[:5]

            if live_matches:
                matches_info = [
                    f"{m.home_team.name} {m.home_score}-{m.away_score} {m.away_team.name} ({m.minute}')"
                    for m in live_matches
                ]
                context_parts.append("Current live matches: " + "; ".join(matches_info))

        # Check for tournament query
        if 'tournament' in message_lower or 'league' in message_lower:
            tournaments = Tournament.objects.filter(is_active=True)[:5]
            if tournaments:
                tourn_info = [t.name for t in tournaments]
                context_parts.append("Active tournaments: " + ", ".join(tourn_info))

        # Check for specific team query
        for word in message_lower.split():
            teams = Team.objects.filter(name__icontains=word)[:3]
            if teams:
                team_info = [f"{t.name} ({t.country})" for t in teams]
                context_parts.append("Matching teams: " + ", ".join(team_info))
                break

        return " | ".join(context_parts) if context_parts else ""
