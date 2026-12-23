"""Partie A : les modèles."""

import pytest
from django.core.management import call_command
from django.db import IntegrityError


def test_a_une_idee_a_ses_champs(idee):
    assert idee.titre == "Un frigo partagé"
    assert idee.description == "Au deuxième étage."
    assert idee.auteur.username == "alice"
    assert idee.creee_le is not None
    assert str(idee) == "Un frigo partagé"


def test_a_une_idee_est_proposee_par_defaut(idee, modeles):
    assert idee.statut == "proposee"
    valeurs = {valeur for valeur, _ in modeles.Idee.Statut.choices}
    assert valeurs == {"proposee", "retenue", "ecartee"}


def test_a_un_vote_relie_une_idee_et_un_votant(idee, bob, modeles):
    modeles.Vote.objects.create(idee=idee, votant=bob)
    assert idee.votes.count() == 1
    assert bob.votes.get().idee == idee


def test_a_un_seul_vote_par_personne(idee, bob, modeles):
    modeles.Vote.objects.create(idee=idee, votant=bob)
    with pytest.raises(IntegrityError):
        modeles.Vote.objects.create(idee=idee, votant=bob)


def test_a_la_permission_de_moderer(db):
    from django.contrib.auth.models import Permission

    assert Permission.objects.filter(codename="moderer_idee").exists()


def test_a_les_migrations_sont_a_jour(db):
    from django.db.migrations.loader import MigrationLoader

    migrations = MigrationLoader(None, ignore_no_migrations=True).disk_migrations
    assert any(application == "idees" for application, _ in migrations)
    call_command("makemigrations", "idees", "--check", "--dry-run", verbosity=0)
