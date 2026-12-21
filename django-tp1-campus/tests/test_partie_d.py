"""Partie D : convertisseur de référence et API JSON."""

import pytest
from django.urls import NoReverseMatch, Resolver404, resolve, reverse


@pytest.mark.parametrize("reference", ["ord-0001", "ORD-1", "ORD0001", "ORD-00012"])
def test_une_reference_mal_formee_ne_correspond_a_aucune_route(reference):
    assert resolve("/materiels/ORD-0001/").view_name == "reservations:materiel"
    with pytest.raises(Resolver404):
        resolve(f"/materiels/{reference}/")


def test_reverse_refuse_une_reference_mal_formee():
    assert reverse("reservations:materiel", args=["ORD-0001"])
    with pytest.raises(NoReverseMatch):
        reverse("reservations:materiel", args=["ord-1"])


def test_api_liste(client):
    reponse = client.get(reverse("api:liste"))
    assert reponse["Content-Type"] == "application/json"
    materiels = reponse.json()["materiels"]
    assert len(materiels) == 8
    assert materiels[0] == {
        "reference": "ORD-0001",
        "nom": "MacBook Air M3",
        "categorie": "ordinateurs",
        "en_service": True,
    }


def test_api_detail(client):
    assert reverse("api:detail", args=["MIC-0001"]) == "/api/materiels/MIC-0001/"
    reponse = client.get("/api/materiels/MIC-0001/")
    assert reponse.json()["nom"] == "Micro Rode NT-USB"


def test_api_repond_en_json_meme_en_cas_d_erreur(client):
    reponse = client.get("/api/materiels/ZZZ-9999/")
    assert reponse.status_code == 404
    assert reponse.json() == {"erreur": "Matériel inconnu"}
