from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from django.utils.safestring import mark_safe
from .models import (
    Sport, Tournament, Team, Match, MatchEvent,
    Commentary, Standing
)


@admin.register(Sport)
class SportAdmin(admin.ModelAdmin):
    list_display = ['name', 'sport_type', 'is_active', 'icon_preview']
    list_filter = ['sport_type', 'is_active']
    search_fields = ['name']
    list_editable = ['is_active']

    def icon_preview(self, obj):
        if obj.icon:
            return format_html('<img src="{}" width="40" height="40" style="object-fit: contain;" />', obj.icon.url)
        return '-'

    icon_preview.short_description = 'Icon'


@admin.register(Tournament)
class TournamentAdmin(admin.ModelAdmin):
    list_display = ['name', 'sport', 'season', 'country', 'start_date', 'end_date', 'is_active', 'logo_preview']
    list_filter = ['sport', 'country', 'is_active', 'start_date']
    search_fields = ['name', 'country', 'season']
    list_editable = ['is_active']
    date_hierarchy = 'start_date'
    readonly_fields = ['api_id']

    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'sport', 'season', 'country')
        }),
        ('Dates', {
            'fields': ('start_date', 'end_date')
        }),
        ('Media', {
            'fields': ('logo',)
        }),
        ('Additional Info', {
            'fields': ('description', 'is_active', 'api_id')
        }),
    )

    def logo_preview(self, obj):
        if obj.logo:
            return format_html('<img src="{}" width="50" height="50" style="object-fit: contain;" />', obj.logo.url)
        return '-'

    logo_preview.short_description = 'Logo'


@admin.register(Team)
class TeamAdmin(admin.ModelAdmin):
    list_display = ['name', 'short_name', 'country', 'sport', 'founded', 'logo_preview']
    list_filter = ['sport', 'country']
    search_fields = ['name', 'short_name', 'country']
    readonly_fields = ['api_id']

    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'short_name', 'sport', 'country')
        }),
        ('Details', {
            'fields': ('founded', 'stadium')
        }),
        ('Media', {
            'fields': ('logo',)
        }),
        ('API', {
            'fields': ('api_id',)
        }),
    )

    def logo_preview(self, obj):
        if obj.logo:
            return format_html('<img src="{}" width="40" height="40" style="object-fit: contain;" />', obj.logo.url)
        return '-'

    logo_preview.short_description = 'Logo'


class MatchEventInline(admin.TabularInline):
    model = MatchEvent
    extra = 0
    readonly_fields = ['created_at']
    fields = ['event_type', 'team', 'player', 'minute', 'extra_time', 'detail']
    can_delete = True


class CommentaryInline(admin.StackedInline):
    model = Commentary
    extra = 0
    readonly_fields = ['created_at']
    fields = ['minute', 'text', 'is_ai_generated']
    can_delete = True


@admin.register(Match)
class MatchAdmin(admin.ModelAdmin):
    list_display = [
        'match_display', 'tournament', 'match_date',
        'status_badge', 'score_display', 'venue'
    ]
    list_filter = ['status', 'tournament', 'match_date']
    search_fields = [
        'home_team__name', 'away_team__name',
        'tournament__name', 'venue'
    ]
    date_hierarchy = 'match_date'
    readonly_fields = ['api_id', 'created_at', 'updated_at']
    inlines = [MatchEventInline, CommentaryInline]

    fieldsets = (
        ('Match Information', {
            'fields': ('tournament', 'home_team', 'away_team', 'match_date', 'venue')
        }),
        ('Match Status', {
            'fields': ('status', 'home_score', 'away_score', 'minute', 'injury_time', 'extra_time')
        }),
        ('Officials', {
            'fields': ('referee', 'round')
        }),
        ('API & Timestamps', {
            'fields': ('api_id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def match_display(self, obj):
        return f"{obj.home_team.short_name} vs {obj.away_team.short_name}"

    match_display.short_description = 'Match'

    def status_badge(self, obj):
        colors = {
            'live': 'red',
            'first_half': 'orange',
            'second_half': 'orange',
            'halftime': 'yellow',
            'finished': 'green',
            'scheduled': 'blue',
            'postponed': 'gray',
            'cancelled': 'darkgray',
        }
        color = colors.get(obj.status, 'gray')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 10px; border-radius: 3px; font-weight: bold;">{}</span>',
            color,
            obj.get_status_display()
        )

    status_badge.short_description = 'Status'

    def score_display(self, obj):
        return f"{obj.home_score} - {obj.away_score}"

    score_display.short_description = 'Score'

    actions = ['mark_as_live', 'mark_as_finished']

    def mark_as_live(self, request, queryset):
        updated = queryset.update(status='live')
        self.message_user(request, f'{updated} matches marked as live.')

    mark_as_live.short_description = 'Mark selected matches as Live'

    def mark_as_finished(self, request, queryset):
        updated = queryset.update(status='finished')
        self.message_user(request, f'{updated} matches marked as finished.')

    mark_as_finished.short_description = 'Mark selected matches as Finished'


@admin.register(MatchEvent)
class MatchEventAdmin(admin.ModelAdmin):
    list_display = ['match', 'event_type', 'player', 'team', 'minute', 'created_at']
    list_filter = ['event_type', 'team', 'created_at']
    search_fields = ['player', 'match__home_team__name', 'match__away_team__name']
    date_hierarchy = 'created_at'
    readonly_fields = ['created_at']

    fieldsets = (
        ('Event Details', {
            'fields': ('match', 'event_type', 'team', 'player')
        }),
        ('Timing', {
            'fields': ('minute', 'extra_time')
        }),
        ('Additional Info', {
            'fields': ('detail', 'created_at')
        }),
    )


@admin.register(Commentary)
class CommentaryAdmin(admin.ModelAdmin):
    list_display = ['match', 'minute', 'text_preview', 'is_ai_generated', 'created_at']
    list_filter = ['is_ai_generated', 'created_at']
    search_fields = ['text', 'match__home_team__name', 'match__away_team__name']
    date_hierarchy = 'created_at'
    readonly_fields = ['created_at']

    def text_preview(self, obj):
        return obj.text[:100] + '...' if len(obj.text) > 100 else obj.text

    text_preview.short_description = 'Commentary'


@admin.register(Standing)
class StandingAdmin(admin.ModelAdmin):
    list_display = [
        'position', 'team', 'tournament', 'played',
        'won', 'drawn', 'lost', 'points', 'goal_difference_display'
    ]
    list_filter = ['tournament']
    search_fields = ['team__name', 'tournament__name']
    ordering = ['tournament', 'position']

    fieldsets = (
        ('Team Information', {
            'fields': ('tournament', 'team', 'position')
        }),
        ('Match Statistics', {
            'fields': ('played', 'won', 'drawn', 'lost')
        }),
        ('Goals', {
            'fields': ('goals_for', 'goals_against', 'goal_difference')
        }),
        ('Points & Form', {
            'fields': ('points', 'form')
        }),
    )

    def goal_difference_display(self, obj):
        if obj.goal_difference > 0:
            return format_html('<span style="color: green;">+{}</span>', obj.goal_difference)
        elif obj.goal_difference < 0:
            return format_html('<span style="color: red;">{}</span>', obj.goal_difference)
        return '0'

    goal_difference_display.short_description = 'GD'


# Customize Admin Site
admin.site.site_header = 'SportScore Live Administration'
admin.site.site_title = 'SportScore Live Admin'
admin.site.index_title = 'Welcome to SportScore Live Administration'
