"""
Simple Sports Assistant for Development
No external API dependencies - uses rule-based responses
"""
from core.models import Match, Tournament, Team
from django.utils import timezone
import random

class SimpleSportsAssistant:
    """
    Simple rule-based sports assistant for development
    """
    
    def __init__(self):
        self.conversation_history = []
    
    def get_response(self, user_message, session_id):
        """Get chatbot response using rule-based logic"""
        try:
            user_message_lower = user_message.lower()
            
            # Handle greetings
            if any(greeting in user_message_lower for greeting in 
                   ['hello', 'hi', 'hey', 'greetings']):
                return self._get_greeting_response()
            
            # Handle live scores query
            elif any(word in user_message_lower for word in 
                    ['live', 'playing', 'now', 'current', 'match']):
                return self._get_live_scores_response()
            
            # Handle fixtures/schedule query
            elif any(word in user_message_lower for word in 
                    ['fixture', 'schedule', 'upcoming', 'next']):
                return self._get_fixtures_response()
            
            # Handle standings query
            elif any(word in user_message_lower for word in 
                    ['standings', 'table', 'rank', 'position']):
                return self._get_standings_response()
            
            # Handle team query
            elif any(word in user_message_lower for word in 
                    ['team', 'club', 'squad']):
                return self._get_teams_response()
            
            # Handle help query
            elif any(word in user_message_lower for word in 
                    ['help', 'what can', 'how to']):
                return self._get_help_response()
            
            # Default response
            else:
                return self._get_default_response()
                
        except Exception as e:
            return "I'm having trouble right now. Please try asking about live scores, fixtures, or teams!"
    
    def _get_greeting_response(self):
        greetings = [
            "Hello! I'm your sports assistant. How can I help you today?",
            "Hi there! Ready to help with sports information!",
            "Greetings! What sports info are you looking for?"
        ]
        return random.choice(greetings)
    
    def _get_live_scores_response(self):
        try:
            # Try to get actual live matches from database
            live_matches = Match.objects.filter(
                status__in=['live', 'first_half', 'second_half', 'halftime']
            ).select_related('home_team', 'away_team')[:3]
            
            if live_matches:
                response = "⚽ Current live matches:\n\n"
                for match in live_matches:
                    response += f"• {match.home_team.name} {match.home_score}-{match.away_score} {match.away_team.name}"
                    if match.minute:
                        response += f" ({match.minute}')"
                    response += "\n"
                return response
            else:
                # Return sample data for demo
                return """⚽ No matches currently live. Here are some recent results:
                
• Manchester United 2-1 Liverpool (Final)
• Barcelona 3-0 Real Madrid (Final)
• Bayern Munich 1-1 Dortmund (FT)

Check back later for live matches!"""
        except Exception:
            return "I'm having trouble accessing live scores right now. Please check the Live Scores page!"
    
    def _get_fixtures_response(self):
        try:
            # Get upcoming matches
            upcoming_matches = Match.objects.filter(
                match_date__gte=timezone.now()
            ).select_related('home_team', 'away_team').order_by('match_date')[:5]
            
            if upcoming_matches:
                response = "📅 Upcoming fixtures:\n\n"
                for match in upcoming_matches:
                    response += f"• {match.home_team.name} vs {match.away_team.name} - {match.match_date.strftime('%b %d, %H:%M')}\n"
                return response
            else:
                return "📅 No upcoming fixtures scheduled. Check back later for new matches!"
        except Exception:
            return "I'm having trouble accessing fixture information. Please check the Fixtures page!"
    
    def _get_standings_response(self):
        try:
            # Get tournament standings
            tournaments = Tournament.objects.filter(is_active=True)[:2]
            
            if tournaments:
                response = "🏆 Current standings:\n\n"
                for tournament in tournaments:
                    standings = tournament.standings.select_related('team').order_by('position')[:5]
                    if standings:
                        response += f"**{tournament.name}**:\n"
                        for standing in standings:
                            response += f"{standing.position}. {standing.team.name} - {standing.points} pts\n"
                        response += "\n"
                return response
            else:
                return """🏆 Sample standings:
                
**Premier League**:
1. Manchester City - 67 pts
2. Arsenal - 65 pts  
3. Liverpool - 62 pts
4. Tottenham - 58 pts
5. Chelsea - 55 pts

Check the Standings page for complete tables!"""
        except Exception:
            return "I'm having trouble accessing standings. Please check the Standings page!"
    
    def _get_teams_response(self):
        try:
            teams = Team.objects.all()[:5]
            if teams:
                response = "👥 Featured teams:\n\n"
                for team in teams:
                    response += f"• {team.name} ({team.country})"
                    if team.founded:
                        response += f" - Founded {team.founded}"
                    response += "\n"
                return response
            else:
                return "👥 No teams in database. Teams will appear here once added!"
        except Exception:
            return "I'm having trouble accessing team information. Please check the Teams page!"
    
    def _get_help_response(self):
        return """❓ I can help you with:
        
• Live scores - Ask "What's playing now?" or "Live matches"
• Fixtures - Ask "Upcoming games" or "Schedule"  
• Standings - Ask "League table" or "Tournament standings"
• Teams - Ask "Teams info" or "Club details"

Try asking me something specific!"""
    
    def _get_default_response(self):
        responses = [
            "I'd be happy to help with sports information! Try asking about live scores, fixtures, or teams.",
            "That's interesting! For sports info, you can ask me about live matches, upcoming fixtures, or team standings.",
            "I'm here to help with sports data! What would you like to know about?"
        ]
        return random.choice(responses)