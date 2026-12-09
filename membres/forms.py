"""Formulaires de l'application membres."""

from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.db import transaction

from .models import Membre

User = get_user_model()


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


class InscriptionForm(forms.Form):
    """Crée un compte Django et le membre associé."""

    prenom = forms.CharField(
        label="Prénom",
        max_length=100,
        widget=forms.TextInput(attrs={"autocomplete": "given-name"}),
    )
    nom = forms.CharField(
        label="Nom",
        max_length=100,
        widget=forms.TextInput(attrs={"autocomplete": "family-name"}),
    )
    email = forms.EmailField(
        label="Adresse e-mail",
        widget=forms.EmailInput(attrs={"autocomplete": "email"}),
    )
    telephone = forms.CharField(
        label="Téléphone",
        max_length=20,
        required=False,
        widget=forms.TextInput(
            attrs={"autocomplete": "tel", "placeholder": "06 12 34 56 78"}
        ),
    )
    password1 = forms.CharField(
        label="Mot de passe",
        strip=False,
        widget=forms.PasswordInput(attrs={"autocomplete": "new-password"}),
        help_text="Au moins 8 caractères, ni trop simple ni entièrement numérique.",
    )
    password2 = forms.CharField(
        label="Confirmer le mot de passe",
        strip=False,
        widget=forms.PasswordInput(attrs={"autocomplete": "new-password"}),
    )

    def clean_email(self):
        """Vérifie que l'e-mail n'est pas déjà utilisé."""
        email = self.cleaned_data["email"].strip().lower()
        if User.objects.filter(username__iexact=email).exists():
            raise ValidationError("Un compte utilise déjà cette adresse e-mail.")
        if Membre.objects.filter(email__iexact=email).exists():
            raise ValidationError("Un membre utilise déjà cette adresse e-mail.")
        return email

    def clean(self):
        """Vérifie la confirmation et la robustesse du mot de passe."""
        donnees = super().clean()
        password1 = donnees.get("password1")
        password2 = donnees.get("password2")

        if password1 and password2 and password1 != password2:
            self.add_error("password2", "Les deux mots de passe ne correspondent pas.")

        if password1 and not self.errors:
            utilisateur = User(
                username=donnees.get("email", ""),
                email=donnees.get("email", ""),
                first_name=donnees.get("prenom", ""),
                last_name=donnees.get("nom", ""),
            )
            try:
                validate_password(password1, utilisateur)
            except ValidationError as erreur:
                self.add_error("password1", erreur)

        return donnees

    @transaction.atomic
    def save(self):
        """Crée le compte puis le membre associé."""
        donnees = self.cleaned_data
        utilisateur = User.objects.create_user(
            username=donnees["email"],
            email=donnees["email"],
            password=donnees["password1"],
            first_name=donnees["prenom"],
            last_name=donnees["nom"],
        )
        return Membre.objects.create(
            utilisateur=utilisateur,
            prenom=donnees["prenom"],
            nom=donnees["nom"],
            email=donnees["email"],
            telephone=donnees["telephone"],
            role=Membre.Role.UTILISATEUR,
            actif=True,
        )


class ConnexionForm(AuthenticationForm):
    """Authentification par e-mail ou identifiant Django."""

    username = forms.CharField(
        label="Adresse e-mail ou identifiant",
        widget=forms.TextInput(
            attrs={"autocomplete": "username", "autofocus": True}
        ),
    )
    password = forms.CharField(
        label="Mot de passe",
        strip=False,
        widget=forms.PasswordInput(attrs={"autocomplete": "current-password"}),
    )
