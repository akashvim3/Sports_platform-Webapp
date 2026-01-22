from django.db import models
from django.utils import timezone


class Sport(models.Model):
    SPORT_TYPES = [
        ('football', 'Football'),
        ('basketball', 'Basketball'),
        ('cricket', 'Cricket'),
        ('tennis', 'Tennis'),
    ]

    name = models.CharField(max_length=100)
    sport_type = models.CharField(max_length=50, choices=SPORT_TYPES)
    icon = models.ImageField(upload_to='sports/', blank=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name

    class Meta:
        ordering = ['name']


class Tournament(models.Model):
    name = models.CharField(max_length=200)
    sport = models.ForeignKey(Sport, on_delete=models.CASCADE, related_name='tournaments')
    season = models.CharField(max_length=50)
    country = models.CharField(max_length=100)
    logo = models.ImageField(upload_to='tournaments/', blank=True)
    start_date = models.DateField()
    end_date = models.DateField()
    api_id = models.CharField(max_length=100, unique=True)
    is_active = models.BooleanField(default=True)
    description = models.TextField(blank=True)

    def __str__(self):
        return f"{self.name} - {self.season}"

    class Meta:
        ordering = ['-start_date']


class Team(models.Model):
    name = models.CharField(max_length=200)
    short_name = models.CharField(max_length=50)
    logo = models.ImageField(upload_to='teams/', blank=True)
    country = models.CharField(max_length=100)
    founded = models.IntegerField(null=True, blank=True)
    stadium = models.CharField(max_length=200, blank=True)
    api_id = models.CharField(max_length=100, unique=True)
    sport = models.ForeignKey(Sport, on_delete=models.CASCADE, related_name='teams')

    def __str__(self):
        return self.name

    class Meta:
        ordering = ['name']


class Match(models.Model):
    STATUS_CHOICES = [
        ('scheduled', 'Scheduled'),
        ('live', 'Live'),
        ('first_half', 'First Half'),
        ('halftime', 'Halftime'),
        ('second_half', 'Second Half'),
        ('finished', 'Finished'),
        ('postponed', 'Postponed'),
        ('cancelled', 'Cancelled'),
    ]

    tournament = models.ForeignKey(Tournament, on_delete=models.CASCADE, related_name='matches')
    home_team = models.ForeignKey(Team, on_delete=models.CASCADE, related_name='home_matches')
    away_team = models.ForeignKey(Team, on_delete=models.CASCADE, related_name='away_matches')
    match_date = models.DateTimeField()
    venue = models.CharField(max_length=200)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='scheduled')
    home_score = models.IntegerField(default=0)
    away_score = models.IntegerField(default=0)
    api_id = models.CharField(max_length=100, unique=True)
    round = models.CharField(max_length=100, blank=True)
    referee = models.CharField(max_length=200, blank=True)

    # Live match data
    minute = models.IntegerField(null=True, blank=True)
    extra_time = models.IntegerField(null=True, blank=True)
    injury_time = models.IntegerField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.home_team.name} vs {self.away_team.name} - {self.match_date.date()}"

    @property
    def is_live(self):
        return self.status in ['live', 'first_half', 'second_half']

    class Meta:
        ordering = ['-match_date']
        verbose_name_plural = 'Matches'


class MatchEvent(models.Model):
    EVENT_TYPES = [
        ('goal', 'Goal'),
        ('yellow_card', 'Yellow Card'),
        ('red_card', 'Red Card'),
        ('substitution', 'Substitution'),
        ('penalty', 'Penalty'),
        ('var', 'VAR Decision'),
    ]

    match = models.ForeignKey(Match, on_delete=models.CASCADE, related_name='events')
    team = models.ForeignKey(Team, on_delete=models.CASCADE)
    player = models.CharField(max_length=200)
    event_type = models.CharField(max_length=20, choices=EVENT_TYPES)
    minute = models.IntegerField()
    extra_time = models.IntegerField(null=True, blank=True)
    detail = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.match} - {self.event_type} at {self.minute}'"

    class Meta:
        ordering = ['minute', 'created_at']


class Commentary(models.Model):
    match = models.ForeignKey(Match, on_delete=models.CASCADE, related_name='commentaries')
    minute = models.IntegerField()
    text = models.TextField()
    is_ai_generated = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.match} - {self.minute}'"

    class Meta:
        ordering = ['-minute', '-created_at']
        verbose_name_plural = 'Commentaries'


class Standing(models.Model):
    tournament = models.ForeignKey(Tournament, on_delete=models.CASCADE, related_name='standings')
    team = models.ForeignKey(Team, on_delete=models.CASCADE)
    position = models.IntegerField()
    played = models.IntegerField(default=0)
    won = models.IntegerField(default=0)
    drawn = models.IntegerField(default=0)
    lost = models.IntegerField(default=0)
    goals_for = models.IntegerField(default=0)
    goals_against = models.IntegerField(default=0)
    goal_difference = models.IntegerField(default=0)
    points = models.IntegerField(default=0)
    form = models.CharField(max_length=10, blank=True)  # Last 5 matches: WWDLL
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.tournament.name} - {self.team.name}"

    class Meta:
        ordering = ['tournament', 'position']
        unique_together = ['tournament', 'team']
