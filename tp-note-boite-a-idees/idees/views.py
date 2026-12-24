import logging

from django.contrib import messages
from django.contrib.auth.decorators import login_required, permission_required
from django.core.exceptions import PermissionDenied
from django.db.models import Count
from django.http import HttpResponseBadRequest
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import IdeeForm
from .models import Idee, Vote

logger = logging.getLogger(__name__)  # le journal « idees »


def idees_avec_votes():
    """Les idées, avec leur auteur et leur nombre de votes, en une requête."""
    return Idee.objects.select_related("auteur").annotate(nb_votes=Count("votes"))


# Partie B


def liste(request):
    idees = idees_avec_votes().exclude(statut=Idee.Statut.ECARTEE)
    idees = idees.order_by("-nb_votes", "-creee_le")
    return render(request, "idees/liste.html", {"idees": idees})


def detail(request, pk):
    idee = get_object_or_404(idees_avec_votes(), pk=pk)
    peut_voter = request.user.is_authenticated and request.user != idee.auteur
    contexte = {"idee": idee, "peut_voter": peut_voter}
    return render(request, "idees/detail.html", contexte)


# Partie C


@login_required
def proposer(request):
    if request.method == "POST":
        form = IdeeForm(request.POST)
        if form.is_valid():
            idee = form.save(commit=False)
            idee.auteur = request.user
            idee.save()
            messages.success(request, "Merci, votre idée est proposée.")
            return redirect("idees:detail", pk=idee.pk)
    else:
        form = IdeeForm()
    return render(request, "idees/formulaire.html", {"form": form})


# Partie D


@require_POST
@login_required
def voter(request, pk):
    idee = get_object_or_404(Idee, pk=pk)
    if idee.auteur == request.user:
        raise PermissionDenied("On ne vote pas pour sa propre idée.")
    _, cree = Vote.objects.get_or_create(idee=idee, votant=request.user)
    if cree:
        messages.success(request, "Votre vote est enregistré.")
    else:
        messages.info(request, "Vous avez déjà voté pour cette idée.")
    return redirect("idees:detail", pk=idee.pk)


# Partie E


@permission_required("idees.moderer_idee", raise_exception=True)
def moderation(request):
    idees = idees_avec_votes().filter(statut=Idee.Statut.PROPOSEE)
    idees = idees.order_by("creee_le")
    contexte = {"idees": idees, "statuts": Idee.Statut}
    return render(request, "idees/moderation.html", contexte)


@require_POST
@permission_required("idees.moderer_idee", raise_exception=True)
def changer_statut(request, pk):
    idee = get_object_or_404(Idee, pk=pk)
    statut = request.POST.get("statut")
    if statut not in (Idee.Statut.RETENUE, Idee.Statut.ECARTEE):
        return HttpResponseBadRequest("Statut inconnu.")
    idee.statut = statut
    idee.save(update_fields=["statut"])
    logger.info(
        "%s a passé l'idée %s au statut %s", request.user.username, idee.pk, statut
    )
    messages.success(request, f"« {idee} » : {idee.get_statut_display().lower()}.")
    return redirect("idees:moderation")
