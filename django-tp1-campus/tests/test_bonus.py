"""Bonus : page 404 du site et décorateur de vue."""


def test_page_404_personnalisee(client):
    reponse = client.get("/nulle-part/")
    assert reponse.status_code == 404
    assert "Retour au catalogue" in reponse.text


def test_le_catalogue_est_chronometre(client):
    assert float(client.get("/")["X-Duree-ms"]) >= 0


def test_le_decorateur_garde_le_nom_de_la_vue():
    from reservations.decorateurs import chronometrer

    def ma_vue(request):
        """Ma vue."""

    assert chronometrer(ma_vue).__name__ == "ma_vue"
