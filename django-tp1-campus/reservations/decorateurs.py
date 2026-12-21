import time
from functools import wraps


def chronometrer(vue):
    """Ajoute à la réponse l'en-tête X-Duree-ms : la durée de la vue."""

    @wraps(vue)  # garde __name__, __doc__… de la vue d'origine
    def vue_chronometree(request, *args, **kwargs):
        debut = time.perf_counter()
        reponse = vue(request, *args, **kwargs)
        duree_ms = (time.perf_counter() - debut) * 1000
        reponse["X-Duree-ms"] = f"{duree_ms:.2f}"
        return reponse

    return vue_chronometree
