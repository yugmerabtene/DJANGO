"""Configuration de l'application membres."""

from django.apps import AppConfig


class MembresConfig(AppConfig):
    """Déclare le nom et le libellé de l'application."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "membres"
    verbose_name = "Gestion des utilisateurs"
