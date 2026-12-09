"""Tests du modèle, des vues, de l'admin et de la commande de données."""

from django.contrib import admin
from django.core.management import call_command
from django.test import TestCase, override_settings
from django.urls import reverse

from .models import Membre


class MembreModelTests(TestCase):
    """Vérifie le comportement de base du modèle."""

    def test_str_affiche_le_nom_complet(self):
        membre = Membre.objects.create(
            prenom="Alice",
            nom="Martin",
            email="alice@example.com",
        )
        self.assertEqual(str(membre), "Alice Martin")

    def test_ordre_par_nom_puis_prenom(self):
        Membre.objects.create(prenom="Zoé", nom="Bernard", email="zoe@example.com")
        Membre.objects.create(prenom="Alice", nom="Bernard", email="alice@example.com")
        noms = list(Membre.objects.values_list("prenom", flat=True))
        self.assertEqual(noms, ["Alice", "Zoé"])


class MembreViewTests(TestCase):
    """Vérifie les écrans de consultation et de gestion."""

    def setUp(self):
        self.alice = Membre.objects.create(
            prenom="Alice",
            nom="Martin",
            email="alice@example.com",
            telephone="06 12 34 56 78",
            role=Membre.Role.ADMINISTRATEUR,
        )
        self.bob = Membre.objects.create(
            prenom="Bob",
            nom="Bernard",
            email="bob@example.com",
            role=Membre.Role.EDITEUR,
        )

    def test_index_affiche_les_membres(self):
        reponse = self.client.get(reverse("membres:index"))
        self.assertEqual(reponse.status_code, 200)
        self.assertContains(reponse, "Alice Martin")
        self.assertContains(reponse, "Bob Bernard")

    def test_recherche_par_nom_ou_email(self):
        reponse = self.client.get(reverse("membres:index"), {"q": "alice"})
        self.assertContains(reponse, "Alice Martin")
        self.assertNotContains(reponse, "Bob Bernard")

        reponse = self.client.get(reverse("membres:index"), {"q": "bob@"})
        self.assertContains(reponse, "Bob Bernard")
        self.assertNotContains(reponse, "Alice Martin")

    def test_tri_recent(self):
        reponse = self.client.get(reverse("membres:index"), {"tri": "recent"})
        self.assertEqual(reponse.status_code, 200)
        self.assertEqual(reponse.context["tri"], "recent")

    def test_pagination(self):
        for numero in range(10):
            Membre.objects.create(
                prenom=f"Prenom{numero}",
                nom=f"Nom{numero}",
                email=f"membre{numero}@example.com",
            )
        page_un = self.client.get(reverse("membres:index"))
        page_deux = self.client.get(reverse("membres:index"), {"page": 2})
        self.assertEqual(len(page_un.context["membres"]), 8)
        self.assertEqual(len(page_deux.context["membres"]), 4)

    def test_detail(self):
        reponse = self.client.get(
            reverse("membres:detail", args=[self.alice.pk])
        )
        self.assertEqual(reponse.status_code, 200)
        self.assertContains(reponse, "alice@example.com")
        self.assertContains(reponse, "Administrateur")

    def test_detail_inexistant_renvoie_404(self):
        reponse = self.client.get(reverse("membres:detail", args=[99999]))
        self.assertEqual(reponse.status_code, 404)

    def test_ajouter_un_membre(self):
        reponse = self.client.post(
            reverse("membres:ajouter"),
            {
                "prenom": "Chloé",
                "nom": "Dubois",
                "email": "CHLOE@EXAMPLE.COM",
                "telephone": "06 00 00 00 00",
                "role": Membre.Role.UTILISATEUR,
                "actif": "on",
            },
            follow=True,
        )
        self.assertEqual(reponse.status_code, 200)
        membre = Membre.objects.get(email="chloe@example.com")
        self.assertEqual(membre.prenom, "Chloé")
        self.assertContains(reponse, "a été ajouté")

    def test_refus_doublon_email(self):
        reponse = self.client.post(
            reverse("membres:ajouter"),
            {
                "prenom": "Alice",
                "nom": "Bis",
                "email": "ALICE@EXAMPLE.COM",
                "role": Membre.Role.UTILISATEUR,
                "actif": "on",
            },
        )
        self.assertEqual(reponse.status_code, 200)
        self.assertContains(reponse, "utilise déjà cette adresse e-mail")
        self.assertEqual(Membre.objects.count(), 2)

    def test_modifier_un_membre(self):
        reponse = self.client.post(
            reverse("membres:modifier", args=[self.bob.pk]),
            {
                "prenom": "Robert",
                "nom": "Bernard",
                "email": "robert@example.com",
                "telephone": "",
                "role": Membre.Role.ADMINISTRATEUR,
                "actif": "on",
            },
            follow=True,
        )
        self.assertEqual(reponse.status_code, 200)
        self.bob.refresh_from_db()
        self.assertEqual(self.bob.prenom, "Robert")
        self.assertEqual(self.bob.role, Membre.Role.ADMINISTRATEUR)
        self.assertContains(reponse, "a été modifié")

    def test_supprimer_demande_confirmation(self):
        reponse = self.client.get(
            reverse("membres:supprimer", args=[self.bob.pk])
        )
        self.assertEqual(reponse.status_code, 200)
        self.assertContains(reponse, "Supprimer définitivement")

    def test_supprimer_apres_confirmation(self):
        reponse = self.client.post(
            reverse("membres:supprimer", args=[self.bob.pk]),
            follow=True,
        )
        self.assertEqual(reponse.status_code, 200)
        self.assertFalse(Membre.objects.filter(pk=self.bob.pk).exists())
        self.assertContains(reponse, "a été supprimé")

    def test_vue_de_test(self):
        reponse = self.client.get(reverse("membres:test"))
        self.assertEqual(reponse.status_code, 200)
        self.assertContains(reponse, "Vue de test")
        self.assertContains(reponse, "2")

    @override_settings(
        DEBUG=False,
        ALLOWED_HOSTS=["testserver"],
        STORAGES={
            "default": {
                "BACKEND": "django.core.files.storage.FileSystemStorage"
            },
            "staticfiles": {
                "BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"
            },
        },
    )
    def test_template_404_personnalise(self):
        reponse = self.client.get("/cette-page-n-existe-pas/")
        self.assertEqual(reponse.status_code, 404)
        self.assertContains(reponse, "Page introuvable", status_code=404)


class MembreAdminTests(TestCase):
    """Vérifie que le modèle est bien configuré dans l'admin."""

    def test_modele_inscrit(self):
        self.assertIn(Membre, admin.site._registry)

    def test_colonnes_principales(self):
        configuration = admin.site._registry[Membre]
        self.assertIn("email", configuration.list_display)
        self.assertIn("actif", configuration.list_display)
        self.assertIn("role", configuration.list_filter)


class CommandeDonneesTests(TestCase):
    """Vérifie la commande de création des données de démonstration."""

    def test_commande_idempotente(self):
        call_command("creer_donnees", verbosity=0)
        premier_total = Membre.objects.count()
        call_command("creer_donnees", verbosity=0)
        self.assertEqual(Membre.objects.count(), premier_total)
        self.assertEqual(premier_total, 4)
