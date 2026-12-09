# Chapitre 14 — Inscription, connexion et compte

## Projet fil rouge — où en est-on ?

L'application gère les membres et l'administration. On ajoute maintenant des
comptes publics : inscription, connexion, espace personnel et suppression de son
propre compte.

À la fin de ce chapitre :

```text
DJANGO/
├── config/
│   └── settings.py              ← [MODIFIÉ]
├── membres/
│   ├── forms.py                 ← [MODIFIÉ]
│   ├── models.py                ← [MODIFIÉ]
│   ├── urls.py                  ← [MODIFIÉ]
│   ├── views.py                 ← [MODIFIÉ]
│   ├── tests.py                 ← [MODIFIÉ]
│   └── migrations/
│       └── 0003_membre_utilisateur.py  ← [NOUVEAU]
├── templates/
│   ├── base.html                ← [MODIFIÉ]
│   └── membres/
│       ├── inscription.html     ← [NOUVEAU]
│       ├── connexion.html       ← [NOUVEAU]
│       ├── mon_compte.html      ← [NOUVEAU]
│       └── supprimer_compte.html ← [NOUVEAU]
└── static/css/style.css         ← [MODIFIÉ]
```

---

## Objectifs

- Relier un membre à un compte Django.
- Créer un compte depuis un formulaire public.
- Se connecter avec une adresse e-mail et un mot de passe.
- Afficher un espace personnel.
- Supprimer son compte et sa fiche membre.
- Distinguer un utilisateur normal d'un administrateur.

---

## 1. Compte Django et fiche membre

Django fournit déjà un modèle `User` qui gère :

- le nom d'utilisateur ;
- le mot de passe stocké via hashing ;
- la connexion et la session ;
- les permissions ;
- le statut actif ;
- l'administration des comptes.

Le modèle `Membre` contient les informations métier : prénom, nom, téléphone,
rôle, statut et dates. On relie les deux avec une relation `OneToOneField`.

**Fichier : `membres/models.py`** (extrait)

```python
from django.conf import settings
from django.db import models


class Membre(models.Model):
    utilisateur = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="membre",
        verbose_name="compte utilisateur",
    )
```

`null=True` est nécessaire pour les membres de démonstration et les fiches
créées directement dans l'admin, qui n'ont pas encore de compte de connexion.

`on_delete=models.CASCADE` signifie que la suppression du compte Django supprime
aussi la fiche membre associée. C'est le comportement attendu pour la suppression
d'un compte personnel.

La relation inverse s'utilise ainsi :

```python
request.user.membre
```

## 2. Les formulaires

Deux formulaires sont ajoutés dans `membres/forms.py` :

- `InscriptionForm` crée le compte et la fiche membre ;
- `ConnexionForm` adapte le formulaire Django pour accepter l'e-mail ou le nom
  d'utilisateur de l'administrateur.

### Inscription

**Fichier : `membres/forms.py`** (extrait)

```python
from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.db import transaction

from .models import Membre

User = get_user_model()


class InscriptionForm(forms.Form):
    prenom = forms.CharField(label="Prénom", max_length=100)
    nom = forms.CharField(label="Nom", max_length=100)
    email = forms.EmailField(label="Adresse e-mail")
    telephone = forms.CharField(
        label="Téléphone", max_length=20, required=False
    )
    password1 = forms.CharField(
        label="Mot de passe",
        strip=False,
        widget=forms.PasswordInput(attrs={"autocomplete": "new-password"}),
    )
    password2 = forms.CharField(
        label="Confirmer le mot de passe",
        strip=False,
        widget=forms.PasswordInput(attrs={"autocomplete": "new-password"}),
    )

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if User.objects.filter(username__iexact=email).exists():
            raise ValidationError("Un compte utilise déjà cette adresse e-mail.")
        if Membre.objects.filter(email__iexact=email).exists():
            raise ValidationError("Un membre utilise déjà cette adresse e-mail.")
        return email

    def clean(self):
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
```

L'adresse e-mail sert d'identifiant de connexion. Elle est normalisée en
minuscules. Les validateurs de mot de passe de Django sont appelés avec
`validate_password`.

`transaction.atomic` évite de créer un compte Django sans fiche membre si une
erreur survient après la première écriture.

### Connexion

**Fichier : `membres/forms.py`** (extrait)

```python
from django.contrib.auth.forms import AuthenticationForm


class ConnexionForm(AuthenticationForm):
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
```

Les utilisateurs inscrits se connectent avec leur e-mail. L'administrateur créé
avec `createsuperuser` peut utiliser son nom d'utilisateur, par exemple `admin`.

## 3. Les vues

**Fichier : `membres/views.py`** (extraits)

```python
from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.shortcuts import redirect, render

from .forms import ConnexionForm, InscriptionForm


def inscription(request):
    if request.user.is_authenticated:
        return redirect("membres:mon_compte")

    if request.method == "POST":
        form = InscriptionForm(request.POST)
        if form.is_valid():
            membre = form.save()
            login(request, membre.utilisateur)
            messages.success(
                request,
                f"Bienvenue {membre.prenom}, votre compte a été créé.",
            )
            return redirect("membres:mon_compte")
    else:
        form = InscriptionForm()

    return render(request, "membres/inscription.html", {"form": form})


class ConnexionView(LoginView):
    template_name = "membres/connexion.html"
    authentication_form = ConnexionForm
    redirect_authenticated_user = True


def deconnexion(request):
    if request.method == "POST":
        logout(request)
        messages.success(request, "Vous êtes déconnecté.")
    return redirect("membres:index")


@login_required
def mon_compte(request):
    membre = getattr(request.user, "membre", None)
    return render(request, "membres/mon_compte.html", {"membre": membre})


@login_required
def supprimer_compte(request):
    if request.user.is_superuser:
        messages.error(
            request,
            "Un compte administrateur ne peut pas être supprimé depuis cette page.",
        )
        return redirect("membres:mon_compte")

    if request.method == "POST":
        utilisateur = request.user
        logout(request)
        utilisateur.delete()
        messages.success(request, "Votre compte a été supprimé.")
        return redirect("membres:index")

    return render(request, "membres/supprimer_compte.html")
```

La suppression se fait uniquement en `POST`, après confirmation. Le compte
Django est supprimé, puis la fiche membre liée est supprimée par la cascade.

Un superutilisateur ne peut pas supprimer son compte depuis cette page : cela
évite de perdre accidentellement le seul accès à l'administration.

## 4. Les URLs

**Fichier : `membres/urls.py`** (extrait)

```python
path("inscription/", views.inscription, name="inscription"),
path("connexion/", views.ConnexionView.as_view(), name="connexion"),
path("deconnexion/", views.deconnexion, name="deconnexion"),
path("mon-compte/", views.mon_compte, name="mon_compte"),
path("mon-compte/supprimer/", views.supprimer_compte, name="supprimer_compte"),
```

Dans `config/settings.py`, la connexion renvoie vers la page publique :

```python
LOGIN_URL = "membres:connexion"
LOGIN_REDIRECT_URL = "membres:index"
LOGOUT_REDIRECT_URL = "membres:index"
```

`@login_required` redirige automatiquement vers `/connexion/` avec un paramètre
`next`.

## 5. Les templates

Quatre templates sont ajoutés dans `templates/membres/` :

| Template | Rôle |
|----------|------|
| `inscription.html` | Formulaire de création de compte |
| `connexion.html` | Formulaire de connexion |
| `mon_compte.html` | Informations du compte et de la fiche membre |
| `supprimer_compte.html` | Confirmation avant suppression |

Les formulaires utilisent `{{ form.as_p }}` et `{% csrf_token %}`.

**Fichier : `templates/base.html`** (extrait)

```html
{% if user.is_authenticated %}
    <a href="{% url 'membres:mon_compte' %}">Mon compte</a>
    {% if user.is_staff %}
        <a href="{% url 'admin:index' %}">Administration</a>
    {% endif %}
    <form class="deconnexion" method="post" action="{% url 'membres:deconnexion' %}">
        {% csrf_token %}
        <button class="lien-navigation" type="submit">Déconnexion</button>
    </form>
{% else %}
    <a href="{% url 'membres:connexion' %}">Connexion</a>
    <a class="lien-inscription" href="{% url 'membres:inscription' %}">Inscription</a>
{% endif %}
```

La déconnexion utilise un formulaire `POST` : elle n'est pas déclenchée par un
simple lien, ce qui évite les déconnexions involontaires.

## 6. Appliquer la migration

```bash
python manage.py makemigrations membres
python manage.py migrate
```

**Résultat attendu**

```text
Migrations for 'membres':
  membres/migrations/0003_membre_utilisateur.py
    + Add field utilisateur to membre
```

La migration ajoute une colonne nullable : les membres existants restent valides
et ne sont pas supprimés.

## 7. Créer l'administrateur

L'administrateur se crée avec la commande Django habituelle :

```bash
python manage.py createsuperuser
```

Exemple :

```text
Username: admin
Email address: admin@example.com
Password:
Password (again):
Superuser created successfully.
```

Avec Docker :

```bash
docker compose exec web python manage.py createsuperuser
```

L'administrateur peut ensuite :

- se connecter à `/admin/` avec son nom d'utilisateur ;
- se connecter à `/connexion/` avec son nom d'utilisateur ou son e-mail ;
- gérer les membres et les comptes depuis l'administration.

Un utilisateur inscrit depuis le site public reçoit automatiquement le rôle
`Utilisateur` et n'a pas accès à l'administration.

## 8. Vérifier avec les tests

```bash
python manage.py test
```

**Résultat attendu**

```text
Ran 33 tests ...
OK
```

Les tests couvrent notamment :

- la création du compte et de la fiche membre ;
- le refus d'un e-mail déjà utilisé ;
- les mots de passe différents ou trop simples ;
- la connexion par e-mail et le mauvais mot de passe ;
- la déconnexion en `POST` ;
- l'accès protégé à l'espace personnel ;
- la suppression du compte et de la fiche membre ;
- la protection du compte superutilisateur.

## 9. Erreurs courantes

| Erreur | Cause |
|--------|-------|
| `no such table: auth_user` | migrations non appliquées |
| `RelatedObjectDoesNotExist` | fiche membre absente pour ce compte |
| connexion refusée | mauvais e-mail ou mot de passe |
| `403 CSRF` | formulaire sans `{% csrf_token %}` |
| compte créé mais pas de membre | transaction ou validation incomplète |
| admin sans fiche membre | normal : l'admin n'est pas un membre public |

## Vérifier dans le navigateur

1. Ouvrir `/inscription/`.
2. Créer un compte avec un e-mail unique.
3. Vérifier l'arrivée sur `/mon-compte/`.
4. Se déconnecter.
5. Se reconnecter avec l'e-mail et le mot de passe.
6. Ouvrir `/mon-compte/supprimer/`, annuler, puis recommencer et confirmer.
7. Vérifier que la fiche membre a aussi disparu de la liste.
8. Créer un superutilisateur avec `createsuperuser`, puis tester `/admin/`.

## Points clés

- Le compte Django gère l'authentification, `Membre` garde les données métier.
- `OneToOneField` relie un compte à une seule fiche membre.
- L'e-mail sert d'identifiant pour les utilisateurs inscrits.
- La suppression du compte supprime la fiche membre par cascade.
- Les pages personnelles sont protégées par `@login_required`.
- La déconnexion et la suppression utilisent des formulaires `POST`.
- L'administrateur reste créé avec `createsuperuser` et conserve l'accès à
  `/admin/`.

---

Précédent : [Admin et utilisateurs](13-admin-utilisateurs.md) | Suivant : [Personnaliser l'admin](15-personnaliser-admin.md)
