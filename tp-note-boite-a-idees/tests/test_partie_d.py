"""Partie D : voter."""


def voter(client, idee):
    return client.post(f"/idees/{idee.pk}/voter/")


def test_d_voter_demande_un_post(client, idee, bob):
    client.force_login(bob)
    assert client.get(f"/idees/{idee.pk}/voter/").status_code == 405


def test_d_voter_demande_une_connexion(client, idee):
    reponse = voter(client, idee)
    assert reponse.status_code == 302
    assert reponse["Location"].startswith("/comptes/login/")
    assert not idee.votes.exists()


def test_d_voter(client, idee, bob):
    client.force_login(bob)
    reponse = voter(client, idee)
    assert reponse.status_code == 302
    assert reponse["Location"] == f"/idees/{idee.pk}/"
    assert idee.votes.get().votant == bob


def test_d_on_ne_vote_qu_une_fois(client, idee, bob):
    client.force_login(bob)
    voter(client, idee)
    page = client.post(f"/idees/{idee.pk}/voter/", follow=True).text
    assert idee.votes.count() == 1
    assert "déjà voté" in page


def test_d_pas_de_vote_pour_sa_propre_idee(client, idee, alice):
    client.force_login(alice)
    assert voter(client, idee).status_code == 403
    assert not idee.votes.exists()


def test_d_une_idee_inconnue(client, idee, bob):
    client.force_login(bob)
    assert client.post(f"/idees/{idee.pk + 1}/voter/").status_code == 404
    assert voter(client, idee).status_code == 302
