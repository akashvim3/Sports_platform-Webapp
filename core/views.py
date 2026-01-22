from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from django.utils import timezone
from datetime import timedelta
from .models import Match, Tournament, Team, Standing, MatchEvent, Commentary
from django.db.models import Q


def index(request):
    """Homepage view"""
    # Get today's live and upcoming matches
    today = timezone.now().date()

    live_matches = Match.objects.filter(
        status__in=['live', 'first_half', 'second_half', 'halftime']
    ).select_related('home_team', 'away_team', 'tournament')[:6]

    upcoming_matches = Match.objects.filter(
        match_date__date=today,
        status='scheduled'
    ).select_related('home_team', 'away_team', 'tournament')[:6]

    featured_tournaments = Tournament.objects.filter(
        is_active=True,
        start_date__lte=today,
        end_date__gte=today
    )[:4]

    context = {
        'live_matches': live_matches,
        'upcoming_matches': upcoming_matches,
        'featured_tournaments': featured_tournaments,
    }
    return render(request, 'index.html', context)


def live_scores(request):
    """Live scores page"""
    live_matches = Match.objects.filter(
        status__in=['live', 'first_half', 'second_half', 'halftime']
    ).select_related('home_team', 'away_team', 'tournament')

    context = {
        'live_matches': live_matches,
    }
    return render(request, 'live_scores.html', context)


def match_detail(request, match_id):
    """Match detail page with live updates"""
    match = get_object_or_404(
        Match.objects.select_related('home_team', 'away_team', 'tournament'),
        id=match_id
    )

    events = match.events.select_related('team').order_by('minute')
    commentaries = match.commentaries.order_by('-minute')[:50]

    context = {
        'match': match,
        'events': events,
        'commentaries': commentaries,
    }
    return render(request, 'match_detail.html', context)


def tournaments(request):
    """Tournaments listing page"""
    active_tournaments = Tournament.objects.filter(
        is_active=True
    ).select_related('sport').order_by('-start_date')

    upcoming_tournaments = Tournament.objects.filter(
        start_date__gt=timezone.now().date()
    ).select_related('sport').order_by('start_date')[:10]

    context = {
        'active_tournaments': active_tournaments,
        'upcoming_tournaments': upcoming_tournaments,
    }
    return render(request, 'tournaments.html', context)


def fixtures(request):
    """Fixtures page"""
    today = timezone.now().date()

    # Get fixtures for next 7 days
    fixtures_dict = {}
    for days_ahead in range(7):
        date = today + timedelta(days=days_ahead)
        day_fixtures = Match.objects.filter(
            match_date__date=date,
            status='scheduled'
        ).select_related('home_team', 'away_team', 'tournament')

        if day_fixtures.exists():
            fixtures_dict[date] = day_fixtures

    context = {
        'fixtures_dict': fixtures_dict,
    }
    return render(request, 'fixtures.html', context)


def standings(request, tournament_id=None):
    """Standings page"""
    tournament = Tournament.objects.filter(is_active=True)

    if tournament_id:
        tournament = get_object_or_404(Tournament, id=tournament_id)
    else:
        tournament = tournament.first()

    if tournament:
        standings_data = Standing.objects.filter(
            tournament=tournament
        ).select_related('team').order_by('position')
    else:
        standings_data = []

    context = {
        'tournaments': tournament,
        'current_tournament': tournament,
        'standings': standings_data,
    }
    return render(request, 'standings.html', context)


def teams(request):
    """Teams page"""
    teams_list = Team.objects.all().select_related('sport').order_by('name')

    context = {
        'teams': teams_list,
    }
    return render(request, 'teams.html', context)


def commentary_view(request, match_id):
    """Commentary page for a specific match"""
    match = get_object_or_404(Match, id=match_id)
    commentaries = match.commentaries.order_by('-minute')

    context = {
        'match': match,
        'commentaries': commentaries,
    }
    return render(request, 'commentary.html', context)


def about(request):
    """About page"""
    return render(request, 'about.html')


# API endpoints for AJAX requests
def api_live_scores(request):
    """API endpoint for live scores"""
    live_matches = Match.objects.filter(
        status__in=['live', 'first_half', 'second_half', 'halftime']
    ).select_related('home_team', 'away_team')

    data = [{
        'id': match.id,
        'home_team': match.home_team.name,
        'away_team': match.away_team.name,
        'home_score': match.home_score,
        'away_score': match.away_score,
        'minute': match.minute,
        'status': match.get_status_display(),
    } for match in live_matches]

    return JsonResponse({'matches': data})


def api_match_events(request, match_id):
    """API endpoint for match events"""
    events = MatchEvent.objects.filter(
        match_id=match_id
    ).select_related('team').order_by('minute')

    data = [{
        'event_type': event.get_event_type_display(),
        'player': event.player,
        'team': event.team.name,
        'minute': event.minute,
        'detail': event.detail,
    } for event in events]

    return JsonResponse({'events': data})
