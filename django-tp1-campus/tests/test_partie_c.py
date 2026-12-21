"""Partie C : routes nommées et premières vues."""

import pytest
from django.urls import reverse


@pytest.mark.parametrize(
    ("nom", "arguments", "url"),
    [
        ("reservations:catalogue", [], "/"),
        ("reservations:categorie", ["salles"], "/categories/salles/"),
        ("reservations:materiel", ["ORD-0001"], "/materiels/ORD-0001/"),
    ],
)
def test_les_routes_sont_nommees(nom, arguments, url):
    assert reverse(nom, args=arguments) == url


def test_le_catalogue_affiche_un_lien_par_materiel(client):
    page = client.get("/").text
    assert page.count('href="/materiels/') == 8
    assert "MacBook Air M3" in page


def test_la_recherche_passe_par_la_chaine_de_requete(client):
    page = client.get("/", {"q": "thinkpad"}).text
    assert "ThinkPad T14" in page
    assert "MacBook Air M3" not in page


def test_le_texte_recherche_reste_dans_le_champ(client):
    assert 'value="micro"' in client.get("/", {"q": "micro"}).text


def test_une_categorie(client):
    page = client.get("/categories/salles/").text
    assert "Studio podcast 204" in page
    assert "MacBook Air M3" not in page


def test_une_fiche(client):
    page = client.get("/materiels/VID-0001/").text
    assert "Vidéoprojecteur Epson" in page
    assert "Hors service" in page


@pytest.mark.parametrize("url", ["/categories/voitures/", "/materiels/ZZZ-9999/"])
def test_ce_qui_n_existe_pas_donne_une_404(client, url):
    # La racine doit répondre : sans route, tout donnerait une 404
    assert client.get("/").status_code == 200
    assert client.get(url).status_code == 404
