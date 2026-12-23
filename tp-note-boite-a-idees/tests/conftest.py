"""Fixtures communes.

Les modèles sont importés dans les fixtures, jamais en tête de fichier :
une partie non faite ne doit pas empêcher les autres tests de tourner.
"""

import pytest


@pytest.fixture
def modeles():
    from idees import models

    return models


@pytest.fixture
def alice(django_user_model, db):
    return django_user_model.objects.create_user("alice", password="x")


@pytest.fixture
def bob(django_user_model, db):
    return django_user_model.objects.create_user("bob", password="x")


@pytest.fixture
def moderateur(django_user_model, db):
    from django.contrib.auth.models import Permission

    utilisateur = django_user_model.objects.create_user("moderation", password="x")
    utilisateur.user_permissions.add(Permission.objects.get(codename="moderer_idee"))
    return utilisateur


@pytest.fixture
def idee(modeles, alice):
    """Une idée d'Alice, sans vote."""
    return modeles.Idee.objects.create(
        titre="Un frigo partagé", description="Au deuxième étage.", auteur=alice
    )


@pytest.fixture
def creer(modeles, alice):
    """creer("Titre", votes=2, statut="retenue") : une idée et ses votes."""
    from django.contrib.auth.models import User

    def fabrique(titre, votes=0, statut="proposee"):
        idee = modeles.Idee.objects.create(
            titre=titre, description="...", auteur=alice, statut=statut
        )
        for n in range(votes):
            votant = User.objects.create_user(f"votant-{titre}-{n}")
            modeles.Vote.objects.create(idee=idee, votant=votant)
        return idee

    return fabrique
