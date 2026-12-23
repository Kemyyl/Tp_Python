"""Partie C : proposer une idée."""

import re

PROPOSER = "/idees/nouvelle/"
SAISIE = {"titre": "Une fontaine à eau", "description": "Près de la cafétéria."}


def test_c_il_faut_etre_connecte(client, db):
    reponse = client.get(PROPOSER)
    assert reponse.status_code == 302
    assert reponse["Location"].startswith("/comptes/login/")


def test_c_le_formulaire_n_a_que_titre_et_description(client, alice):
    client.force_login(alice)
    page = client.get(PROPOSER).text
    assert 'name="titre"' in page and 'name="description"' in page
    assert 'name="auteur"' not in page and 'name="statut"' not in page


def test_c_proposer_une_idee(client, alice, modeles):
    client.force_login(alice)
    reponse = client.post(PROPOSER, SAISIE)
    idee = modeles.Idee.objects.get()
    assert idee.auteur == alice and idee.statut == "proposee"
    assert reponse.status_code == 302
    assert reponse["Location"] == f"/idees/{idee.pk}/"


def test_c_un_message_confirme(client, alice):
    client.force_login(alice)
    page = client.post(PROPOSER, SAISIE, follow=True).text
    assert re.search(r'class="message[^"]*"', page)


def test_c_un_titre_trop_court_est_refuse(client, alice, modeles):
    client.force_login(alice)
    reponse = client.post(PROPOSER, SAISIE | {"titre": "  Eau "})
    assert reponse.status_code == 200
    assert "au moins 5 caractères" in reponse.text
    assert not modeles.Idee.objects.exists()
