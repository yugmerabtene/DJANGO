"""Modèle de données des utilisateurs."""

from django.conf import settings
from django.db import models


class Membre(models.Model):
    """Représente un utilisateur enregistré dans l'application."""

    class Role(models.TextChoices):
        UTILISATEUR = "utilisateur", "Utilisateur"
        EDITEUR = "editeur", "Éditeur"
        ADMINISTRATEUR = "administrateur", "Administrateur"

    utilisateur = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="membre",
        verbose_name="compte utilisateur",
    )
    prenom = models.CharField("prénom", max_length=100)
    nom = models.CharField("nom", max_length=100)
    email = models.EmailField("adresse e-mail", unique=True)
    telephone = models.CharField("téléphone", max_length=20, blank=True)
    role = models.CharField(
        "rôle",
        max_length=20,
        choices=Role.choices,
        default=Role.UTILISATEUR,
    )
    actif = models.BooleanField("compte actif", default=True)
    date_inscription = models.DateField("date d'inscription", auto_now_add=True)
    date_modification = models.DateTimeField("dernière modification", auto_now=True)

    class Meta:
        verbose_name = "membre"
        verbose_name_plural = "membres"
        ordering = ["nom", "prenom"]
        indexes = [
            models.Index(fields=["nom", "prenom"]),
            models.Index(fields=["actif"]),
        ]

    def __str__(self):
        """Affiche le membre avec son nom complet."""
        return f"{self.prenom} {self.nom}"
