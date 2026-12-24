from django.urls import path

from . import views

app_name = "idees"

urlpatterns = [
    path("", views.liste, name="liste"),
    path("idees/nouvelle/", views.proposer, name="proposer"),
    path("idees/<int:pk>/", views.detail, name="detail"),
    path("idees/<int:pk>/voter/", views.voter, name="voter"),
    path("idees/<int:pk>/statut/", views.changer_statut, name="statut"),
    path("moderation/", views.moderation, name="moderation"),
]
