from django.urls import path
from . import views

app_name = 'core'

urlpatterns = [
    path('', views.index, name='index'),
    path('live-scores/', views.live_scores, name='live_scores'),
    path('match/<int:match_id>/', views.match_detail, name='match_detail'),
    path('tournaments/', views.tournaments, name='tournaments'),
    path('fixtures/', views.fixtures, name='fixtures'),
    path('standings/', views.standings, name='standings'),
    path('standings/<int:tournament_id>/', views.standings, name='tournament_standings'),
    path('teams/', views.teams, name='teams'),
    path('match/<int:match_id>/commentary/', views.commentary_view, name='commentary'),
    path('about/', views.about, name='about'),

    # API endpoints
    path('api/live-scores/', views.api_live_scores, name='api_live_scores'),
    path('api/match/<int:match_id>/events/', views.api_match_events, name='api_match_events'),
]
