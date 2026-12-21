from django.urls import path

from . import views

app_name = "api"

urlpatterns = [
    path("materiels/", views.api_liste, name="liste"),
    path("materiels/<reference:reference>/", views.api_detail, name="detail"),
]
