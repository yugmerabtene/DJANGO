"""Tests du modèle, des vues, de l'admin et de la commande de données."""

from django.contrib import admin
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase, override_settings
from django.urls import reverse

from .models import Membre

User = get_user_model()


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


class InscriptionTests(TestCase):
    """Vérifie la création d'un compte public."""

    url = reverse("membres:inscription")

    def donnees(self, **extra):
        donnees = {
            "prenom": "Nina",
            "nom": "Petit",
            "email": "NINA@EXAMPLE.COM",
            "telephone": "06 11 22 33 44",
            "password1": "MotDePasseSolide123!",
            "password2": "MotDePasseSolide123!",
        }
        donnees.update(extra)
        return donnees

    def test_page_inscription_accessible(self):
        reponse = self.client.get(self.url)
        self.assertEqual(reponse.status_code, 200)
        self.assertContains(reponse, "Créer un compte")

    def test_inscription_cree_compte_et_membre(self):
        reponse = self.client.post(self.url, self.donnees(), follow=True)

        self.assertEqual(reponse.status_code, 200)
        utilisateur = User.objects.get(username="nina@example.com")
        self.assertTrue(utilisateur.check_password("MotDePasseSolide123!"))
        self.assertEqual(utilisateur.email, "nina@example.com")
        self.assertEqual(utilisateur.first_name, "Nina")

        membre = Membre.objects.get(email="nina@example.com")
        self.assertEqual(membre.utilisateur, utilisateur)
        self.assertEqual(membre.role, Membre.Role.UTILISATEUR)
        self.assertTrue(membre.actif)

        self.assertEqual(int(self.client.session["_auth_user_id"]), utilisateur.pk)
        self.assertContains(reponse, "Bienvenue Nina")
        self.assertContains(reponse, "Mon compte")

    def test_inscription_refuse_email_deja_utilise(self):
        Membre.objects.create(
            prenom="Alice",
            nom="Martin",
            email="nina@example.com",
        )
        reponse = self.client.post(self.url, self.donnees())

        self.assertEqual(reponse.status_code, 200)
        self.assertContains(reponse, "utilise déjà cette adresse e-mail")
        self.assertFalse(User.objects.filter(username="nina@example.com").exists())
        self.assertEqual(Membre.objects.count(), 1)

    def test_inscription_refuse_mots_de_passe_differents(self):
        reponse = self.client.post(
            self.url,
            self.donnees(password2="AutreMotDePasse123!"),
        )

        self.assertEqual(reponse.status_code, 200)
        self.assertContains(reponse, "ne correspondent pas")
        self.assertFalse(User.objects.filter(username="nina@example.com").exists())

    def test_inscription_refuse_mot_de_passe_trop_simple(self):
        reponse = self.client.post(
            self.url,
            self.donnees(password1="12345678", password2="12345678"),
        )

        self.assertEqual(reponse.status_code, 200)
        self.assertContains(reponse, "trop courant")
        self.assertFalse(User.objects.filter(username="nina@example.com").exists())

    def test_utilisateur_connecte_est_redirige(self):
        utilisateur = User.objects.create_user(
            username="connecte@example.com",
            email="connecte@example.com",
            password="MotDePasseSolide123!",
        )
        self.client.force_login(utilisateur)

        reponse = self.client.get(self.url)
        self.assertRedirects(reponse, reverse("membres:mon_compte"))


class ConnexionTests(TestCase):
    """Vérifie la connexion et la déconnexion."""

    def setUp(self):
        self.utilisateur = User.objects.create_user(
            username="alice@example.com",
            email="alice@example.com",
            password="MotDePasseSolide123!",
            first_name="Alice",
            last_name="Martin",
        )
        self.membre = Membre.objects.create(
            utilisateur=self.utilisateur,
            prenom="Alice",
            nom="Martin",
            email="alice@example.com",
        )

    def test_page_connexion_accessible(self):
        reponse = self.client.get(reverse("membres:connexion"))
        self.assertEqual(reponse.status_code, 200)
        self.assertContains(reponse, "Se connecter")

    def test_connexion_avec_email(self):
        reponse = self.client.post(
            reverse("membres:connexion"),
            {
                "username": "alice@example.com",
                "password": "MotDePasseSolide123!",
            },
        )
        self.assertRedirects(reponse, reverse("membres:index"))
        self.assertEqual(int(self.client.session["_auth_user_id"]), self.utilisateur.pk)

    def test_connexion_refuse_mauvais_mot_de_passe(self):
        reponse = self.client.post(
            reverse("membres:connexion"),
            {
                "username": "alice@example.com",
                "password": "MauvaisMotDePasse123!",
            },
        )
        self.assertEqual(reponse.status_code, 200)
        self.assertContains(reponse, "Adresse e-mail ou identifiant")
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_deconnexion_par_post(self):
        self.client.force_login(self.utilisateur)
        reponse = self.client.post(reverse("membres:deconnexion"), follow=True)

        self.assertEqual(reponse.status_code, 200)
        self.assertNotIn("_auth_user_id", self.client.session)
        self.assertContains(reponse, "Vous êtes déconnecté")


class CompteTests(TestCase):
    """Vérifie l'espace personnel et la suppression du compte."""

    def setUp(self):
        self.utilisateur = User.objects.create_user(
            username="bob@example.com",
            email="bob@example.com",
            password="MotDePasseSolide123!",
            first_name="Bob",
            last_name="Bernard",
        )
        self.membre = Membre.objects.create(
            utilisateur=self.utilisateur,
            prenom="Bob",
            nom="Bernard",
            email="bob@example.com",
            role=Membre.Role.EDITEUR,
        )

    def test_mon_compte_demande_connexion(self):
        reponse = self.client.get(reverse("membres:mon_compte"))
        self.assertRedirects(
            reponse,
            f"{reverse('membres:connexion')}?next={reverse('membres:mon_compte')}",
        )

    def test_mon_compte_affiche_les_informations(self):
        self.client.force_login(self.utilisateur)
        reponse = self.client.get(reverse("membres:mon_compte"))

        self.assertEqual(reponse.status_code, 200)
        self.assertContains(reponse, "bob@example.com")
        self.assertContains(reponse, "Bob Bernard")

    def test_supprimer_compte_demande_confirmation(self):
        self.client.force_login(self.utilisateur)
        reponse = self.client.get(reverse("membres:supprimer_compte"))

        self.assertEqual(reponse.status_code, 200)
        self.assertContains(reponse, "Supprimer définitivement")

    def test_supprimer_compte_supprime_utilisateur_et_membre(self):
        self.client.force_login(self.utilisateur)
        reponse = self.client.post(
            reverse("membres:supprimer_compte"),
            follow=True,
        )

        self.assertEqual(reponse.status_code, 200)
        self.assertFalse(User.objects.filter(pk=self.utilisateur.pk).exists())
        self.assertFalse(Membre.objects.filter(pk=self.membre.pk).exists())
        self.assertNotIn("_auth_user_id", self.client.session)
        self.assertContains(reponse, "Votre compte a été supprimé")

    def test_superutilisateur_ne_peut_pas_supprimer_son_compte(self):
        admin = User.objects.create_superuser(
            username="admin",
            email="admin@example.com",
            password="MotDePasseAdmin123!",
        )
        self.client.force_login(admin)
        reponse = self.client.post(
            reverse("membres:supprimer_compte"),
            follow=True,
        )

        self.assertEqual(reponse.status_code, 200)
        self.assertTrue(User.objects.filter(pk=admin.pk).exists())
        self.assertContains(reponse, "ne peut pas être supprimé")
