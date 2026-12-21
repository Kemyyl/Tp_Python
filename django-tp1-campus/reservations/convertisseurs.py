class ReferenceConverter:
    """Trois lettres majuscules, un tiret, quatre chiffres : ORD-0001."""

    regex = r"[A-Z]{3}-[0-9]{4}"

    def to_python(self, value):
        # Appelé à la résolution : texte de l'URL -> argument de la vue
        return value

    def to_url(self, value):
        # Appelé par reverse() et {% url %} : argument -> texte de l'URL
        return value
