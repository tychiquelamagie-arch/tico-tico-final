from django.contrib import admin
from .models import League, Match, Prediction

@admin.register(League)
class LeagueAdmin(admin.ModelAdmin):
    list_display = ('name', 'country')
    search_fields = ('name', 'country')

@admin.register(Match)
class MatchAdmin(admin.ModelAdmin):
    list_display = ('home_team', 'away_team', 'league', 'match_date', 'status')
    list_filter = ('status', 'league', 'match_date')
    search_fields = ('home_team', 'away_team')

@admin.register(Prediction)
class PredictionAdmin(admin.ModelAdmin):
    list_display = ('match', 'bet_type', 'odds', 'access_type', 'status')
    list_filter = ('access_type', 'status', 'created_at')
    search_fields = ('match__home_team', 'match__away_team', 'bet_type')

from .models import Profile

@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'is_vip', 'vip_expires_at')
    list_filter = ('is_vip',)
    search_fields = ('user__username', 'user__email')