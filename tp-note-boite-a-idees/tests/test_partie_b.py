"""Partie B : la liste et la fiche."""


def test_b_la_liste_compte_les_votes(client, creer):
    creer("Une idée populaire", votes=2)
    creer("Une idée discrète", votes=1)
    page = client.get("/").text
    assert "2 votes" in page
    assert "1 vote<" in page


def test_b_les_plus_votees_d_abord(client, creer):
    creer("Moyenne", votes=1)
    creer("Gagnante", votes=3)
    creer("Sans voix")
    page = client.get("/").text
    assert page.index("Gagnante") < page.index("Moyenne") < page.index("Sans voix")


def test_b_les_idees_ecartees_sont_masquees(client, creer):
    creer("Retenue par l'école", statut="retenue")
    creer("Hors sujet", statut="ecartee")
    page = client.get("/").text
    assert "Retenue par l" in page
    assert "Hors sujet" not in page


def test_b_une_seule_requete_pour_la_liste(client, creer, django_assert_num_queries):
    for n in range(10):
        creer(f"Idée numéro {n}", votes=n % 3)
    with django_assert_num_queries(1):
        client.get("/")


def test_b_la_fiche_d_une_idee(client, creer):
    idee = creer("Des bancs dans la cour", votes=2)
    page = client.get(f"/idees/{idee.pk}/").text
    assert "Des bancs dans la cour" in page
    assert "alice" in page
    assert "2 votes" in page


def test_b_une_idee_inconnue(client, idee):
    assert client.get(f"/idees/{idee.pk}/").status_code == 200
    assert client.get(f"/idees/{idee.pk + 1}/").status_code == 404
