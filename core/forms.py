from django import forms
from .models import Match, Team, Tournament

class MatchFilterForm(forms.Form):
    tournament = forms.ModelChoiceField(
        queryset=Tournament.objects.filter(is_active=True),
        required=False,
        empty_label="All Tournaments"
    )
    team = forms.ModelChoiceField(
        queryset=Team.objects.all(),
        required=False,
        empty_label="All Teams"
    )
    date_from = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'type': 'date'})
    )
    date_to = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'type': 'date'})
    )

class CommentaryForm(forms.Form):
    match = forms.ModelChoiceField(queryset=Match.objects.all())
    minute = forms.IntegerField(min_value=0, max_value=120)
    text = forms.CharField(widget=forms.Textarea)
