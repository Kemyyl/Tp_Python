from django.conf import settings
from django.db import models


class Idee(models.Model):
    class Statut(models.TextChoices):
        PROPOSEE = "proposee", "Proposée"
        RETENUE = "retenue", "Retenue"
        ECARTEE = "ecartee", "Écartée"

    titre = models.CharField(max_length=120)
    description = models.TextField()
    auteur = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="idees"
    )
    creee_le = models.DateTimeField("créée le", auto_now_add=True)
    statut = models.CharField(
        max_length=10, choices=Statut, default=Statut.PROPOSEE
    )

    class Meta:
        verbose_name = "idée"
        permissions = [("moderer_idee", "Peut modérer les idées")]

    def __str__(self):
        return self.titre


class Vote(models.Model):
    idee = models.ForeignKey(Idee, on_delete=models.CASCADE, related_name="votes")
    votant = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="votes"
    )

    class Meta:
        constraints = [
            # Un seul vote par personne et par idée : c'est la base qui le garantit
            models.UniqueConstraint(fields=["idee", "votant"], name="vote_unique")
        ]

    def __str__(self):
        return f"{self.votant} → {self.idee}"
