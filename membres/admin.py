"""Personnalisation de l'administration Django."""

from django.contrib import admin

from .models import Membre


@admin.register(Membre)
class MembreAdmin(admin.ModelAdmin):
    """Configure l'affichage et les actions sur les membres."""

    list_display = (
        "prenom",
        "nom",
        "email",
        "role",
        "actif",
        "utilisateur",
        "date_inscription",
    )
    list_display_links = ("prenom", "nom")
    list_filter = ("actif", "role", "date_inscription")
    list_editable = ("actif",)
    search_fields = ("prenom", "nom", "email", "utilisateur__username")
    ordering = ("nom", "prenom")
    readonly_fields = ("date_inscription", "date_modification")
    list_select_related = ("utilisateur",)
    actions = ("activer_membres", "desactiver_membres")
    fieldsets = (
        ("Identité", {"fields": ("prenom", "nom", "email", "telephone")}),
        ("Compte", {"fields": ("utilisateur", "role", "actif")}),
        ("Dates", {"fields": ("date_inscription", "date_modification")}),
    )

    @admin.action(description="Activer les membres sélectionnés")
    def activer_membres(self, request, queryset):
        """Active les comptes sélectionnés."""
        nombre = queryset.update(actif=True)
        self.message_user(request, f"{nombre} membre(s) activé(s).")

    @admin.action(description="Désactiver les membres sélectionnés")
    def desactiver_membres(self, request, queryset):
        """Désactive les comptes sélectionnés."""
        nombre = queryset.update(actif=False)
        self.message_user(request, f"{nombre} membre(s) désactivé(s).")
