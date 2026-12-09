"""Commande de création de données de démonstration."""

from django.core.management.base import BaseCommand

from membres.models import Membre

MEMBRES = [
    {
        "prenom": "Alice",
        "nom": "Martin",
        "email": "alice.martin@example.com",
        "telephone": "06 12 34 56 78",
        "role": Membre.Role.ADMINISTRATEUR,
    },
    {
        "prenom": "Bob",
        "nom": "Bernard",
        "email": "bob.bernard@example.com",
        "telephone": "06 23 45 67 89",
        "role": Membre.Role.EDITEUR,
    },
    {
        "prenom": "Chloé",
        "nom": "Dubois",
        "email": "chloe.dubois@example.com",
        "telephone": "06 34 56 78 90",
        "role": Membre.Role.UTILISATEUR,
    },
    {
        "prenom": "David",
        "nom": "Petit",
        "email": "david.petit@example.com",
        "telephone": "06 45 67 89 01",
        "role": Membre.Role.UTILISATEUR,
        "actif": False,
    },
]


class Command(BaseCommand):
    """Crée quelques membres sans dupliquer les adresses e-mail."""

    help = "Ajoute des membres de démonstration à la base de données."

    def handle(self, *args, **options):
        crees = 0
        for donnees in MEMBRES:
            _, nouveau = Membre.objects.get_or_create(
                email=donnees["email"],
                defaults=donnees,
            )
            if nouveau:
                crees += 1
        self.stdout.write(
            self.style.SUCCESS(
                f"{crees} membre(s) créé(s), {len(MEMBRES) - crees} déjà présent(s)."
            )
        )
