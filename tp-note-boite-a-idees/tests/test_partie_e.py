"""Partie E : la modération (qualité)."""

import logging


def test_e_la_moderation_est_reservee(client, alice):
    client.force_login(alice)
    assert client.get("/moderation/").status_code == 403


def test_e_le_moderateur_voit_les_idees_proposees(client, moderateur, creer):
    creer("À trancher")
    creer("Déjà retenue", statut="retenue")
    client.force_login(moderateur)
    page = client.get("/moderation/").text
    assert "À trancher" in page and "Déjà retenue" not in page


def test_e_retenir_une_idee_et_le_tracer(client, moderateur, idee, caplog):
    client.force_login(moderateur)
    with caplog.at_level(logging.INFO, logger="idees"):
        reponse = client.post(f"/idees/{idee.pk}/statut/", {"statut": "retenue"})
    idee.refresh_from_db()
    assert idee.statut == "retenue"
    assert reponse.status_code == 302
    trace = caplog.records[-1]
    assert trace.levelname == "INFO" and trace.name.startswith("idees")
    assert "moderation" in trace.getMessage() and str(idee.pk) in trace.getMessage()


def test_e_un_statut_inconnu_est_refuse(client, moderateur, idee):
    client.force_login(moderateur)
    reponse = client.post(f"/idees/{idee.pk}/statut/", {"statut": "supprimee"})
    assert reponse.status_code == 400
    idee.refresh_from_db()
    assert idee.statut == "proposee"


def test_e_changer_un_statut_demande_un_post(client, moderateur, idee):
    client.force_login(moderateur)
    assert client.get(f"/idees/{idee.pk}/statut/").status_code == 405
