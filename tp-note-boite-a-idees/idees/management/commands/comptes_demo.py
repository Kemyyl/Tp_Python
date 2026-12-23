"""Fourni. manage.py comptes_demo : alice et bob (étudiants), moderation."""

from django.contrib.auth.models import Permission, User
from django.core.management.base import BaseCommand

MOT_DE_PASSE = "idees-demo"


class Command(BaseCommand):
    help = "Crée les comptes de démonstration (mot de passe : idees-demo)."

    def handle(self, *args, **options):
        for nom in ("alice", "bob", "moderation"):
            utilisateur, _ = User.objects.get_or_create(username=nom)
            utilisateur.set_password(MOT_DE_PASSE)
            utilisateur.save()
        permission = Permission.objects.filter(codename="moderer_idee").first()
        if permission is None:
            self.stdout.write(
                "Permission moderer_idee absente : relancez après la partie A."
            )
        else:
            User.objects.get(username="moderation").user_permissions.add(permission)
        self.stdout.write(f"Comptes prêts, mot de passe : {MOT_DE_PASSE}")
