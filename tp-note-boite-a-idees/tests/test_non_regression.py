"""Ce qui marche dès le départ, et doit continuer de marcher. Non noté."""

import pytest
from django.core.management import call_command


@pytest.mark.django_db
def test_non_regression_page_de_connexion(client):
    assert client.get("/comptes/login/").status_code == 200


@pytest.mark.django_db
def test_non_regression_administration(client):
    assert client.get("/admin/").status_code == 302


@pytest.mark.django_db
def test_non_regression_comptes_demo():
    from django.contrib.auth.models import User

    call_command("comptes_demo", verbosity=0)
    assert User.objects.filter(username__in=["alice", "bob", "moderation"]).count() == 3
