from django.urls import path

from . import views

app_name = "reservations"

urlpatterns = [
    path("", views.catalogue, name="catalogue"),
    path("categories/<slug:categorie>/", views.par_categorie, name="categorie"),
    path("materiels/<reference:reference>/", views.fiche, name="materiel"),
]
