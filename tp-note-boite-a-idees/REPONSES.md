# TP noté · La boîte à idées · Explications

Résultat : **31 tests verts** (23 exigences A à D, 5 qualité E, 3 non-régression), `ruff` sans erreur.

Lancer le projet :

```
uv sync
uv run python manage.py migrate
uv run python manage.py comptes_demo     # alice, bob, moderation · mot de passe idees-demo
uv run python manage.py runserver
uv run pytest
```

## Où est quoi

| Fichier | Rôle |
|---|---|
| `idees/models.py` | `Idee` (avec `Statut`) et `Vote` |
| `idees/admin.py` | Les deux modèles dans l'administration |
| `idees/forms.py` | `IdeeForm` : titre et description, contrôle du titre |
| `idees/views.py` | Les vues de B à E |
| `idees/urls.py` | Les routes nommées, `app_name = "idees"` |
| `idees/templates/idees/` | `liste`, `detail`, `formulaire`, `moderation`, plus deux morceaux réutilisés : `_carte.html` et `_votes.html` |
| `idees/migrations/0001_initial.py` | Créée par `makemigrations` |

---

## Partie A : les modèles

```python
class Idee(models.Model):
    class Statut(models.TextChoices):
        PROPOSEE = "proposee", "Proposée"
        RETENUE = "retenue", "Retenue"
        ECARTEE = "ecartee", "Écartée"
    ...
    creee_le = models.DateTimeField("créée le", auto_now_add=True)
    statut = models.CharField(max_length=10, choices=Statut, default=Statut.PROPOSEE)

    class Meta:
        permissions = [("moderer_idee", "Peut modérer les idées")]
```

- **`TextChoices`** : la base stocke la valeur (`"retenue"`), et l'affichage utilise le libellé (`get_statut_display()` donne « Retenue »). Dans le code, on écrit `Idee.Statut.RETENUE`, jamais la chaîne en dur.
- **`auto_now_add=True`** : la date est remplie une seule fois, à la création. `auto_now` la mettrait à jour à chaque `save()`.
- **`ForeignKey(settings.AUTH_USER_MODEL, ...)`** : on pointe vers le modèle utilisateur configuré, pas directement vers `User`.
- **`related_name="idees"` / `"votes"`** : ils permettent d'écrire `alice.idees.all()`, `idee.votes.count()` et `bob.votes.all()`.
- **`on_delete=CASCADE`** : supprimer une idée supprime ses votes, et supprimer un utilisateur supprime ses idées et ses votes.
- **La permission** est déclarée dans `Meta.permissions`. La migration la crée en base, et la commande `comptes_demo` la donne au compte `moderation`.

```python
class Vote(models.Model):
    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["idee", "votant"], name="vote_unique")
        ]
```

- **Un seul vote par personne : c'est la base qui le garantit.** Un second `INSERT` identique lève une `IntegrityError`, quel que soit le chemin : vue, admin, shell, ou deux clics simultanés. Une vérification en Python (`if not Vote.objects.filter(...).exists()`) ne protège pas contre deux requêtes qui arrivent en même temps.

## Partie B : la liste et la fiche

```python
def idees_avec_votes():
    return Idee.objects.select_related("auteur").annotate(nb_votes=Count("votes"))

def liste(request):
    idees = idees_avec_votes().exclude(statut=Idee.Statut.ECARTEE)
    idees = idees.order_by("-nb_votes", "-creee_le")
```

- **Une seule requête SQL** :
  - `select_related("auteur")` fait une jointure (`JOIN`) avec la table des utilisateurs. Sans lui, chaque `{{ idee.auteur.username }}` lancerait une requête.
  - `annotate(nb_votes=Count("votes"))` compte les votes dans la même requête (`LEFT JOIN` + `GROUP BY`). Chaque idée reçoit un attribut `nb_votes`. Avec `idee.votes.count()` dans le template, on aurait une requête par idée.
  - Sans ces deux appels, on retombe sur le problème **N+1** : 1 requête pour la liste, puis N requêtes pour les idées.
- **Le tri** `-nb_votes` met les plus votées d'abord. En cas d'égalité, `-creee_le` met les plus récentes d'abord.
- **`exclude(statut=ECARTEE)`** masque les idées écartées. Les idées proposées et retenues restent visibles.
- **« 2 votes / 1 vote / 0 votes »** : dans `_votes.html`, on écrit `{{ nb }} vote{{ nb|pluralize }}`. `pluralize` ajoute « s » sauf quand la valeur vaut 1.
- **La fiche** fait `get_object_or_404(idees_avec_votes(), pk=pk)` : une idée inconnue donne une 404 au lieu d'une erreur 500. Elle réutilise la même requête annotée pour afficher le nombre de votes.
- La route `idees/<int:pk>/` utilise le convertisseur `int`, donc `/idees/nouvelle/` ne peut pas être pris pour une fiche.

## Partie C : proposer une idée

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

- **`fields` ne contient que titre et description.** Même si quelqu'un envoie `auteur=...` ou `statut=retenue` dans le POST, le formulaire l'ignore.
- **`clean_<champ>`** est la validation d'un seul champ. L'erreur s'affiche sous ce champ et `is_valid()` renvoie `False`. Le `CharField` retire déjà les espaces autour (`strip=True` par défaut), donc `"  Eau "` devient `"Eau"`, soit 3 caractères, et le titre est refusé.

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

- **`@login_required`** : un visiteur non connecté reçoit une 302 vers `/comptes/login/?next=/idees/nouvelle/` (setting `LOGIN_URL`).
- **`commit=False`** : on récupère l'objet sans l'enregistrer, on renseigne l'auteur avec l'utilisateur connecté, puis on appelle `save()`.
- **Formulaire invalide** : on réaffiche la page (statut 200) avec les erreurs, et rien n'est enregistré.
- **POST, puis redirection** : après un enregistrement, on redirige. Si l'utilisateur rafraîchit la page, il ne renvoie pas le formulaire.
- **Le message** survit à la redirection et s'affiche une seule fois. C'est `base.html` qui l'affiche, avec `class="message ..."`.

## Partie D : voter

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

| Situation | Réponse | Qui la produit |
|---|---|---|
| GET (ou autre méthode que POST) | 405 | `@require_POST` |
| Pas connecté | 302 vers la connexion | `@login_required` |
| Idée inconnue | 404 | `get_object_or_404` |
| Vote pour sa propre idée | 403 | `raise PermissionDenied` |
| Second vote | 302 vers la fiche, message « déjà voté » | `get_or_create` renvoie `cree=False` |
| Vote accepté | 302 vers la fiche | `redirect` |

- **Pourquoi POST ?** Voter modifie la base. Un lien `<a>` est un GET, et un robot ou le préchargement du navigateur pourrait le suivre à la place de l'utilisateur. Un formulaire POST est aussi protégé par le jeton CSRF (`{% csrf_token %}`).
- **Ordre des décorateurs :** `@require_POST` est le plus extérieur. Il est donc vérifié en premier, et un GET reçoit une 405 avant toute autre vérification.
- **403 ou 404 ?** L'idée existe et on sait qui vous êtes : l'action est *interdite*, donc 403.
- **Le bouton « Voter »** n'apparaît sur la fiche que si `peut_voter` est vrai, c'est-à-dire si l'utilisateur est connecté et n'est pas l'auteur. La vue revérifie quand même côté serveur : cacher un bouton ne protège rien.

## Partie E : la modération

```python
@permission_required("idees.moderer_idee", raise_exception=True)
def moderation(request): ...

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

- **`raise_exception=True`** : sans permission, on obtient une 403. Sans ce paramètre, Django redirigerait vers la connexion, ce qui n'a pas de sens pour quelqu'un déjà connecté.
- **Le nom de la permission** s'écrit `"application.codename"`, ici `"idees.moderer_idee"`. Dans les templates, on la teste avec `perms.idees.moderer_idee`, ce que fait le menu de `base.html`.
- **Les deux boutons** sont dans le même formulaire : `<button name="statut" value="retenue">`. Seul le bouton cliqué envoie sa valeur.
- **400 pour toute autre valeur** : on n'accepte jamais une donnée du client sans la vérifier. Sans ce contrôle, un POST `statut=nimporte` enregistrerait une valeur hors des choix, car `save()` n'appelle pas la validation.
- **`update_fields=["statut"]`** : seule la colonne `statut` est écrite.
- **Le journal** : `logger = logging.getLogger(__name__)` crée le journal `idees.views`, enfant de `idees`, qui est configuré au niveau INFO dans `settings.LOGGING`. On obtient en console : `INFO idees.views : moderation a passé l'idée 3 au statut retenue`. On passe les valeurs en paramètres (`%s`) plutôt qu'avec une f-string : le message n'est construit que s'il est vraiment écrit.

## Organisation des templates

- Toutes les pages font `{% extends "idees/base.html" %}` et remplissent `{% block titre %}` et `{% block contenu %}`.
- `_votes.html` est le seul endroit où le pluriel de « vote » est écrit. Il est inclus par la liste, la fiche et la modération avec `{% include "idees/_votes.html" with nb=idee.nb_votes %}`.
- `_carte.html` est le résumé d'une idée affiché dans la liste.
- Les liens utilisent `{% url 'idees:detail' idee.pk %}`, jamais une adresse écrite en dur : si une route change, les liens suivent.

---

## Questions probables à l'oral

**Que se passe-t-il si on retire `select_related("auteur")` ?**
Le test `test_b_une_seule_requete_pour_la_liste` échoue : on passe à 1 + N requêtes, car chaque `idee.auteur.username` relance une requête.

**Si on remplace `annotate` par `{{ idee.votes.count }}` dans le template ?**
On obtient le même affichage, mais une requête `COUNT` par idée. Il devient aussi impossible de trier par nombre de votes en base.

**Si on supprime la `UniqueConstraint` ?**
`get_or_create` protège encore la vue dans le cas normal, mais pas l'admin ni deux requêtes simultanées. `test_a_un_seul_vote_par_personne` échoue. Si on modifie un modèle, il faut refaire `makemigrations`, sinon `test_a_les_migrations_sont_a_jour` échoue.

**Si on oublie `commit=False` ?**
`form.save()` essaie d'enregistrer une idée sans auteur, et la base la refuse (`IntegrityError` : `auteur_id` ne peut pas être NULL).

**Si on retire `@require_POST` de `voter` ?**
Un simple GET (un lien, un robot) ferait voter. Le test du 405 échoue.

**Si on enlève `raise_exception=True` ?**
Alice serait redirigée vers la connexion (302) au lieu d'obtenir une 403.

**Pourquoi le titre est-il contrôlé dans le formulaire et pas dans le modèle ?**
C'est une erreur de saisie : on veut l'afficher sous le champ. Pour qu'elle s'applique aussi dans l'admin, on pourrait ajouter un `validators=[MinLengthValidator(5)]` sur le champ, mais il ne retirerait pas les espaces autour.

**Pourquoi un message flash plutôt qu'une erreur de formulaire pour « déjà voté » ?**
Il n'y a pas de formulaire à corriger : c'est une information sur le résultat d'une action, affichée après la redirection.

**Comment ajouter « Remettre en proposée » à la modération ?**
Ajouter un bouton `value="proposee"` dans `moderation.html`, et ajouter `Idee.Statut.PROPOSEE` au tuple des valeurs acceptées dans `changer_statut`.
