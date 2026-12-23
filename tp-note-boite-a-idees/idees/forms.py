from django import forms

from .models import Idee


class IdeeForm(forms.ModelForm):
    class Meta:
        model = Idee
        fields = ["titre", "description"]  # l'auteur vient de la vue, pas du formulaire

    def clean_titre(self):
        # Le champ CharField a déjà retiré les espaces autour (strip=True par défaut)
        titre = self.cleaned_data["titre"].strip()
        if len(titre) < 5:
            raise forms.ValidationError("Le titre doit faire au moins 5 caractères.")
        return titre
