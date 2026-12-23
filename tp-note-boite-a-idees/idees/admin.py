from django.contrib import admin

from .models import Idee, Vote


@admin.register(Idee)
class IdeeAdmin(admin.ModelAdmin):
    list_display = ["titre", "auteur", "statut", "creee_le"]
    list_filter = ["statut"]
    search_fields = ["titre", "description"]


@admin.register(Vote)
class VoteAdmin(admin.ModelAdmin):
    list_display = ["idee", "votant"]
