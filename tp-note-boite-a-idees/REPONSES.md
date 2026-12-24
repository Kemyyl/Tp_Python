# TP noté · La boîte à idées · Réponses

## Partie A : les modèles

`idees/models.py`

```python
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
    statut = models.CharField(max_length=10, choices=Statut, default=Statut.PROPOSEE)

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
            models.UniqueConstraint(fields=["idee", "votant"], name="vote_unique")
        ]
```

`idees/admin.py`

```python
@admin.register(Idee)
class IdeeAdmin(admin.ModelAdmin):
    list_display = ["titre", "auteur", "statut", "creee_le"]
    list_filter = ["statut"]
    search_fields = ["titre", "description"]


@admin.register(Vote)
class VoteAdmin(admin.ModelAdmin):
    list_display = ["idee", "votant"]
```

Commandes : `makemigrations`, `migrate`, `comptes_demo`.

## Partie B : la liste et la fiche

`idees/views.py`

```python
def idees_avec_votes():
    return Idee.objects.select_related("auteur").annotate(nb_votes=Count("votes"))


def liste(request):
    idees = idees_avec_votes().exclude(statut=Idee.Statut.ECARTEE)
    idees = idees.order_by("-nb_votes", "-creee_le")
    return render(request, "idees/liste.html", {"idees": idees})


def detail(request, pk):
    idee = get_object_or_404(idees_avec_votes(), pk=pk)
    peut_voter = request.user.is_authenticated and request.user != idee.auteur
    return render(request, "idees/detail.html", {"idee": idee, "peut_voter": peut_voter})
```

- Non écartées : `exclude(statut=ECARTEE)`.
- Plus votées puis plus récentes : `order_by("-nb_votes", "-creee_le")`.
- Une seule requête : `select_related("auteur")` + `annotate(Count("votes"))`.
- « 2 votes, 1 vote, 0 votes » : `{{ nb }} vote{{ nb|pluralize }}` dans `_votes.html`.
- Idée inconnue : `get_object_or_404` donne la 404.
- Templates : `liste.html` et `detail.html` font `{% extends "idees/base.html" %}` et remplissent `{% block contenu %}`.

## Partie C : proposer une idée

`idees/forms.py`

```python
class IdeeForm(forms.ModelForm):
    class Meta:
        model = Idee
        fields = ["titre", "description"]

    def clean_titre(self):
        titre = self.cleaned_data["titre"].strip()
        if len(titre) < 5:
            raise forms.ValidationError("Le titre doit faire au moins 5 caractères.")
        return titre
```

`idees/views.py`

```python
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
```

- Réservée aux connectés : `@login_required`.
- Seulement titre et description : `fields = ["titre", "description"]`.
- Auteur = utilisateur connecté : `commit=False` puis `idee.auteur = request.user`.
- Titre trop court : `clean_titre`.
- Message puis redirection : `messages.success` puis `redirect("idees:detail", ...)`.

## Partie D : voter

`idees/views.py`

```python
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
```

| Exigence | Réponse |
|---|---|
| POST uniquement, sinon 405 | `@require_POST` |
| Connecté, sinon page de connexion | `@login_required` |
| Idée inconnue : 404 | `get_object_or_404` |
| Sa propre idée : 403 | `raise PermissionDenied` |
| Second vote : rien créé, « déjà voté » | `get_or_create` renvoie `cree=False` |
| Redirection vers la fiche | `redirect("idees:detail", pk=idee.pk)` |

Bouton dans `detail.html` :

```html
{% if peut_voter %}
  <form method="post" action="{% url 'idees:voter' idee.pk %}">
    {% csrf_token %}
    <button>Voter</button>
  </form>
{% endif %}
```

## Partie E : la modération

`idees/views.py`

```python
logger = logging.getLogger(__name__)


@permission_required("idees.moderer_idee", raise_exception=True)
def moderation(request):
    idees = idees_avec_votes().filter(statut=Idee.Statut.PROPOSEE).order_by("creee_le")
    return render(request, "idees/moderation.html", {"idees": idees, "statuts": Idee.Statut})


@require_POST
@permission_required("idees.moderer_idee", raise_exception=True)
def changer_statut(request, pk):
    idee = get_object_or_404(Idee, pk=pk)
    statut = request.POST.get("statut")
    if statut not in (Idee.Statut.RETENUE, Idee.Statut.ECARTEE):
        return HttpResponseBadRequest("Statut inconnu.")
    idee.statut = statut
    idee.save(update_fields=["statut"])
    logger.info("%s a passé l'idée %s au statut %s", request.user.username, idee.pk, statut)
    return redirect("idees:moderation")
```

Boutons dans `moderation.html` :

```html
<form method="post" action="{% url 'idees:statut' idee.pk %}">
  {% csrf_token %}
  <button name="statut" value="{{ statuts.RETENUE }}">Retenir</button>
  <button name="statut" value="{{ statuts.ECARTEE }}">Écarter</button>
</form>
```

- Sans permission : 403 grâce à `raise_exception=True`.
- Autre valeur que `retenue` ou `ecartee` : `HttpResponseBadRequest` (400).
- Journal `idees`, niveau INFO, nom du modérateur et numéro de l'idée : `logger.info(...)`.
- Retour à `/moderation/` : `redirect("idees:moderation")`.

## Les routes

`idees/urls.py`

```python
app_name = "idees"

urlpatterns = [
    path("", views.liste, name="liste"),
    path("idees/nouvelle/", views.proposer, name="proposer"),
    path("idees/<int:pk>/", views.detail, name="detail"),
    path("idees/<int:pk>/voter/", views.voter, name="voter"),
    path("idees/<int:pk>/statut/", views.changer_statut, name="statut"),
    path("moderation/", views.moderation, name="moderation"),
]
```
