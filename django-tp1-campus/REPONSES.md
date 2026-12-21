# TP 1 · Réponses

Binôme :

## Question 1

Le **projet** `config` est le site dans son ensemble : sa configuration
(`settings.py`), ses routes racines (`urls.py`), ses points d'entrée de serveur
(`wsgi.py`, `asgi.py`). Il n'y en a qu'un.

L'**application** `reservations` est une brique fonctionnelle : ses vues, ses
routes, ses templates, demain ses modèles. Un projet assemble plusieurs
applications, et une application bien écrite peut être réutilisée dans un autre
projet.

## Question 2

`/etat/` fonctionne encore : la route est déclarée dans `config/urls.py`, qui
importe directement la vue. Le routage ne dépend pas d'`INSTALLED_APPS`.

Les templates, en revanche, ne sont plus trouvés (`TemplateDoesNotExist`) :
avec `APP_DIRS = True`, Django ne cherche les dossiers `templates/` que dans les
applications installées. Les modèles, les migrations et l'admin seraient aussi
ignorés. Essai fait : 10 tests échouent, tous sur `TemplateDoesNotExist`.

## Question 3

Le cas « introuvable » ne peut pas passer inaperçu. Avec `None`, si l'appelant
oublie de tester, l'erreur apparaît plus loin et ailleurs
(`'NoneType' object has no attribute 'nom'`). Avec une exception, on obtient
une erreur claire à l'endroit du problème, avec la référence dans le message.
Le code appelant choisit où la traiter (`try/except`), et le chemin normal reste
lisible, sans `if materiel is None` partout. Enfin, le type de retour est
honnête : toujours un `Materiel`.

## Question 4

L'étoile rend les paramètres qui suivent **nommés obligatoirement** :
`filtrer(texte="mac")` est accepté, `filtrer("mac")` lève une `TypeError`.
L'appel est lisible (on voit quel critère on donne), on ne peut pas inverser
texte et catégorie par erreur, et on pourra ajouter ou réordonner des critères
plus tard sans casser les appels existants.

## Question 5

`{% url %}` fait un *reverse* : il calcule l'adresse à partir du nom de la route.
Si on change l'adresse dans `urls.py` (par exemple `/materiels/` devient
`/equipements/`), tous les liens suivent automatiquement. Une adresse écrite en
dur devrait être corrigée dans chaque template, et un oubli donne un lien cassé
sans aucune erreur. En plus, le reverse passe par le convertisseur et refuse une
référence mal formée (`NoReverseMatch`), et l'espace de noms `reservations:`
évite les collisions avec les routes d'autres applications.

## Question 6

Le **chemin** désigne *une ressource* : `/materiels/ORD-0001/` est une page qui
existe ou non (404 sinon), qu'on peut mettre en favori, et dont le segment est
obligatoire.

La **chaîne de requête** porte des *paramètres facultatifs* sur une ressource :
recherche, filtres, tri, pagination. `/?q=thinkpad` reste la page catalogue,
juste filtrée ; sans `q` elle fonctionne, et une recherche sans résultat donne
une page 200 vide, pas une 404. C'est aussi ce qu'un formulaire en `GET` produit
naturellement.

## Question 7

`catalogue.py` est du Python pur, indépendant du web (partie B : aucune vue,
aucune route). Il sert aussi à des scripts, des tests, et à l'API, qui doit
répondre en JSON et non avec la page 404 du site. C'est **la vue** qui traduit
l'erreur métier `MaterielIntrouvable` en réponse HTTP adaptée à son contexte :
`Http404` pour le site, `JsonResponse(..., status=404)` pour l'API. Chaque
couche garde sa responsabilité.

## Question 8

- `/materiels/ord-0001/` : c'est **le routeur** (le résolveur d'URL). Aucune
  route ne correspond, car la regex du convertisseur `reference` exige des
  majuscules. La vue n'est jamais appelée ; Django lève `Resolver404`.
- `/materiels/ZZZ-9999/` : la référence est bien formée, la route correspond
  et **la vue** `fiche` est appelée. C'est elle qui décide : `chercher` lève
  `MaterielIntrouvable`, qu'elle transforme en `Http404`.

## Question 9

`/etat/` n'atteint plus la vue `etat` : il est capturé par la nouvelle route,
car `etat` est un slug valide (lettres, chiffres, tirets, soulignés). Django
essaie les routes **dans l'ordre** et s'arrête à la première qui correspond.
Il faut placer les routes génériques après les routes précises. Toutes les
pages à un seul segment seraient avalées de la même manière.

## Question 10

L'application mobile est un programme, pas un humain : elle attend du JSON
qu'elle peut décoder (`reponse.json()`). Une page HTML ferait échouer son
analyseur ou l'obligerait à deviner l'erreur. L'API garde donc un format
constant même en cas d'erreur : le **statut 404** dit « introuvable » de
manière standard, et le corps `{"erreur": "Matériel inconnu"}` donne un message
exploitable. La page 404 du site, avec son lien « Retour au catalogue », est
faite pour un navigateur.
