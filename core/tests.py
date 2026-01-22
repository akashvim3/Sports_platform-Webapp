from django.test import TestCase, Client
from django.urls import reverse
from django.utils import timezone
from datetime import timedelta
from .models import Sport, Tournament, Team, Match, MatchEvent, Commentary, Standing


class SportModelTest(TestCase):
    """Test cases for Sport model"""

    def setUp(self):
        self.sport = Sport.objects.create(
            name='Football',
            sport_type='football',
            is_active=True
        )

    def test_sport_creation(self):
        """Test sport is created correctly"""
        self.assertEqual(self.sport.name, 'Football')
        self.assertEqual(self.sport.sport_type, 'football')
        self.assertTrue(self.sport.is_active)

    def test_sport_str_representation(self):
        """Test string representation of sport"""
        self.assertEqual(str(self.sport), 'Football')


class TeamModelTest(TestCase):
    """Test cases for Team model"""

    def setUp(self):
        self.sport = Sport.objects.create(
            name='Football',
            sport_type='football'
        )
        self.team = Team.objects.create(
            name='Manchester United',
            short_name='MUN',
            country='England',
            sport=self.sport,
            api_id='team_001',
            founded=1878
        )

    def test_team_creation(self):
        """Test team is created correctly"""
        self.assertEqual(self.team.name, 'Manchester United')
        self.assertEqual(self.team.short_name, 'MUN')
        self.assertEqual(self.team.country, 'England')
        self.assertEqual(self.team.founded, 1878)

    def test_team_str_representation(self):
        """Test string representation of team"""
        self.assertEqual(str(self.team), 'Manchester United')


class TournamentModelTest(TestCase):
    """Test cases for Tournament model"""

    def setUp(self):
        self.sport = Sport.objects.create(
            name='Football',
            sport_type='football'
        )
        self.tournament = Tournament.objects.create(
            name='Premier League',
            sport=self.sport,
            season='2024-2025',
            country='England',
            start_date=timezone.now().date(),
            end_date=timezone.now().date() + timedelta(days=365),
            api_id='tournament_001'
        )

    def test_tournament_creation(self):
        """Test tournament is created correctly"""
        self.assertEqual(self.tournament.name, 'Premier League')
        self.assertEqual(self.tournament.season, '2024-2025')
        self.assertEqual(self.tournament.country, 'England')


class MatchModelTest(TestCase):
    """Test cases for Match model"""

    def setUp(self):
        self.sport = Sport.objects.create(
            name='Football',
            sport_type='football'
        )
        self.tournament = Tournament.objects.create(
            name='Premier League',
            sport=self.sport,
            season='2024-2025',
            country='England',
            start_date=timezone.now().date(),
            end_date=timezone.now().date() + timedelta(days=365),
            api_id='tournament_001'
        )
        self.home_team = Team.objects.create(
            name='Manchester United',
            short_name='MUN',
            country='England',
            sport=self.sport,
            api_id='team_001'
        )
        self.away_team = Team.objects.create(
            name='Liverpool',
            short_name='LIV',
            country='England',
            sport=self.sport,
            api_id='team_002'
        )
        self.match = Match.objects.create(
            tournament=self.tournament,
            home_team=self.home_team,
            away_team=self.away_team,
            match_date=timezone.now(),
            venue='Old Trafford',
            status='scheduled',
            api_id='match_001'
        )

    def test_match_creation(self):
        """Test match is created correctly"""
        self.assertEqual(self.match.home_team.name, 'Manchester United')
        self.assertEqual(self.match.away_team.name, 'Liverpool')
        self.assertEqual(self.match.status, 'scheduled')

    def test_match_is_live_property(self):
        """Test is_live property"""
        self.assertFalse(self.match.is_live)

        self.match.status = 'live'
        self.match.save()
        self.assertTrue(self.match.is_live)

    def test_match_str_representation(self):
        """Test string representation of match"""
        expected = f"{self.home_team.name} vs {self.away_team.name} - {self.match.match_date.date()}"
        self.assertEqual(str(self.match), expected)


class MatchEventModelTest(TestCase):
    """Test cases for MatchEvent model"""

    def setUp(self):
        self.sport = Sport.objects.create(name='Football', sport_type='football')
        self.tournament = Tournament.objects.create(
            name='Premier League',
            sport=self.sport,
            season='2024-2025',
            country='England',
            start_date=timezone.now().date(),
            end_date=timezone.now().date() + timedelta(days=365),
            api_id='tournament_001'
        )
        self.team = Team.objects.create(
            name='Manchester United',
            short_name='MUN',
            country='England',
            sport=self.sport,
            api_id='team_001'
        )
        self.match = Match.objects.create(
            tournament=self.tournament,
            home_team=self.team,
            away_team=Team.objects.create(
                name='Liverpool',
                short_name='LIV',
                country='England',
                sport=self.sport,
                api_id='team_002'
            ),
            match_date=timezone.now(),
            venue='Old Trafford',
            status='live',
            api_id='match_001'
        )
        self.event = MatchEvent.objects.create(
            match=self.match,
            team=self.team,
            player='Bruno Fernandes',
            event_type='goal',
            minute=25
        )

    def test_event_creation(self):
        """Test match event is created correctly"""
        self.assertEqual(self.event.player, 'Bruno Fernandes')
        self.assertEqual(self.event.event_type, 'goal')
        self.assertEqual(self.event.minute, 25)


class ViewsTest(TestCase):
    """Test cases for views"""

    def setUp(self):
        self.client = Client()
        self.sport = Sport.objects.create(name='Football', sport_type='football')
        self.tournament = Tournament.objects.create(
            name='Premier League',
            sport=self.sport,
            season='2024-2025',
            country='England',
            start_date=timezone.now().date(),
            end_date=timezone.now().date() + timedelta(days=365),
            api_id='tournament_001'
        )

    def test_index_view(self):
        """Test index page loads correctly"""
        response = self.client.get(reverse('core:index'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'index.html')

    def test_live_scores_view(self):
        """Test live scores page loads correctly"""
        response = self.client.get(reverse('core:live_scores'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'live_scores.html')

    def test_tournaments_view(self):
        """Test tournaments page loads correctly"""
        response = self.client.get(reverse('core:tournaments'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'tournaments.html')

    def test_api_live_scores(self):
        """Test API endpoint for live scores"""
        response = self.client.get(reverse('core:api_live_scores'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'], 'application/json')


class APIClientTest(TestCase):
    """Test cases for API client"""

    def test_api_client_initialization(self):
        """Test API client initializes correctly"""
        from .api_client import SportsAPIClient
        client = SportsAPIClient()
        self.assertIsNotNone(client.base_url)
        self.assertIsNotNone(client.api_key)
