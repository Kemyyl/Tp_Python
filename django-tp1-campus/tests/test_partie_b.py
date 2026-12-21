"""Partie B : le catalogue, en Python pur. Aucune requête HTTP ici."""

import pytest


def references(**criteres):
    from reservations.catalogue import filtrer

    return [materiel.reference for materiel in filtrer(**criteres)]


def test_chercher_une_reference():
    from reservations.catalogue import chercher

    assert chercher("CAM-0001").nom == "Caméra Sony ZV-E10"


def test_chercher_une_reference_inconnue():
    from reservations.catalogue import MaterielIntrouvable, chercher

    with pytest.raises(MaterielIntrouvable, match="ZZZ-9999"):
        chercher("ZZZ-9999")


def test_filtrer_sans_critere_renvoie_tout():
    assert len(references()) == 8


@pytest.mark.parametrize(
    ("texte", "attendu"),
    [
        ("thinkpad", ["ORD-0002"]),
        ("  CAMÉRA ", ["CAM-0001"]),
        ("sal-", ["SAL-0101", "SAL-0204"]),
        ("inexistant", []),
    ],
)
def test_filtrer_par_texte(texte, attendu):
    assert references(texte=texte) == attendu


def test_filtrer_par_categorie():
    assert references(categorie="salles") == ["SAL-0101", "SAL-0204"]


def test_les_criteres_se_cumulent():
    assert references(texte="0001", categorie="audiovisuel") == [
        "CAM-0001",
        "MIC-0001",
        "VID-0001",
    ]


def test_compter_par_categorie():
    from reservations.catalogue import compter_par_categorie

    assert list(compter_par_categorie().items()) == [
        ("audiovisuel", 3),
        ("ordinateurs", 3),
        ("salles", 2),
    ]
