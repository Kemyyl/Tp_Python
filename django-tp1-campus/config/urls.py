"""Routes du site Campus."""

from django.contrib import admin
from django.urls import include, path, register_converter

from reservations import views
from reservations.convertisseurs import ReferenceConverter

# Un convertisseur s'enregistre une seule fois, avant d'être utilisé dans une route
register_converter(ReferenceConverter, "reference")

urlpatterns = [
    path("admin/", admin.site.urls),
    path("etat/", views.etat, name="etat"),
    path("api/", include("reservations.urls_api")),
    path("", include("reservations.urls")),
]

# Bonus E.1 : page 404 du site (visible seulement quand DEBUG = False)
handler404 = "reservations.views.page_introuvable"
