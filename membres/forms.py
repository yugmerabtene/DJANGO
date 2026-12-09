"""Formulaires de l'application membres."""

from django import forms
from django.core.exceptions import ValidationError

from .models import Membre


class MembreForm(forms.ModelForm):
    """Formulaire de création et de modification d'un membre."""

    class Meta:
        model = Membre
        fields = ["prenom", "nom", "email", "telephone", "role", "actif"]
        widgets = {
            "prenom": forms.TextInput(attrs={"autocomplete": "given-name"}),
            "nom": forms.TextInput(attrs={"autocomplete": "family-name"}),
            "email": forms.EmailInput(attrs={"autocomplete": "email"}),
            "telephone": forms.TextInput(
                attrs={"autocomplete": "tel", "placeholder": "06 12 34 56 78"}
            ),
        }

    def clean_email(self):
        """Normalise l'adresse e-mail et refuse les doublons."""
        email = self.cleaned_data["email"].strip().lower()
        doublons = Membre.objects.filter(email=email)
        if self.instance.pk:
            doublons = doublons.exclude(pk=self.instance.pk)
        if doublons.exists():
            raise ValidationError("Un membre utilise déjà cette adresse e-mail.")
        return email
