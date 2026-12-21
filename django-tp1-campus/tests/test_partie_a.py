"""Partie A : le site démarre."""

from django.apps import apps
from django.conf import settings


def test_l_application_est_installee():
    assert apps.is_installed("reservations")


def test_le_site_est_en_francais_a_l_heure_de_paris():
    assert settings.LANGUAGE_CODE == "fr"
    assert settings.TIME_ZONE == "Europe/Paris"


def test_la_page_etat_repond_ok(client):
    reponse = client.get("/etat/")
    assert reponse.status_code == 200
    assert reponse.content == b"OK"
    assert reponse["Content-Type"].startswith("text/plain")
