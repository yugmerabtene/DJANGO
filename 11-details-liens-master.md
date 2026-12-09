# Chapitre 11 — Détails, formulaire et template maître

## Projet fil rouge — où en est-on ?

On ajoute la fiche détaillée, le formulaire, la suppression et le gabarit commun.
À la fin de ce chapitre :

```text
DJANGO/
├── config/
├── membres/
│   ├── forms.py                    ← [NOUVEAU]
│   ├── urls.py                     ← [MODIFIÉ]
│   └── views.py                    ← [MODIFIÉ]
└── templates/
    ├── base.html                   ← [NOUVEAU]
    └── membres/
        ├── index.html              ← [MODIFIÉ]
        ├── details.html            ← [NOUVEAU]
        ├── formulaire.html         ← [NOUVEAU]
        └── confirmer_suppression.html ← [NOUVEAU]
```

---

![Parcours CRUD de l'application](static/images/crud.svg)

## Objectifs

- Utiliser `get_object_or_404`.
- Créer un formulaire Django.
- Ajouter, modifier et supprimer un membre.
- Protéger les formulaires avec `{% csrf_token %}`.
- Éviter la répétition avec un template maître.
- Afficher les messages de succès.

---

## 1. La fiche détaillée

**Fichier : `membres/views.py`** (modifié)

```python
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render

from .forms import MembreForm
from .models import Membre


def detail(request, membre_id):
    """Affiche la fiche complète d'un membre."""
    membre = get_object_or_404(Membre, pk=membre_id)
    return render(request, "membres/details.html", {"membre": membre})
```

`get_object_or_404` renvoie la page 404 si l'identifiant n'existe pas. C'est plus
court et plus sûr que :

```python
try:
    membre = Membre.objects.get(pk=membre_id)
except Membre.DoesNotExist:
    ...
```

## 2. Le formulaire

**Fichier : `membres/forms.py`** (nouveau)

```python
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
```

`ModelForm` génère les champs à partir du modèle. `clean_email()` ajoute une
règle métier : e-mail en minuscules et sans doublon.

## 3. Les vues CRUD

**Fichier : `membres/views.py`** (modifié)

```python
def ajouter(request):
    """Crée un membre à partir du formulaire."""
    if request.method == "POST":
        form = MembreForm(request.POST)
        if form.is_valid():
            membre = form.save()
            messages.success(request, f"{membre} a été ajouté.")
            return redirect("membres:detail", membre_id=membre.pk)
    else:
        form = MembreForm()

    return render(
        request,
        "membres/formulaire.html",
        {"form": form, "titre": "Ajouter un membre", "bouton": "Ajouter"},
    )


def modifier(request, membre_id):
    """Modifie un membre existant."""
    membre = get_object_or_404(Membre, pk=membre_id)

    if request.method == "POST":
        form = MembreForm(request.POST, instance=membre)
        if form.is_valid():
            membre = form.save()
            messages.success(request, f"{membre} a été modifié.")
            return redirect("membres:detail", membre_id=membre.pk)
    else:
        form = MembreForm(instance=membre)

    return render(
        request,
        "membres/formulaire.html",
        {
            "form": form,
            "membre": membre,
            "titre": f"Modifier {membre}",
            "bouton": "Enregistrer",
        },
    )


def supprimer(request, membre_id):
    """Demande confirmation puis supprime un membre."""
    membre = get_object_or_404(Membre, pk=membre_id)

    if request.method == "POST":
        nom = str(membre)
        membre.delete()
        messages.success(request, f"{nom} a été supprimé.")
        return redirect("membres:index")

    return render(
        request,
        "membres/confirmer_suppression.html",
        {"membre": membre},
    )
```

Le schéma est classique :

1. GET affiche le formulaire vide ou rempli.
2. POST valide les données.
3. En cas de succès, redirection vers une autre page (principe POST/Redirect/GET).
4. En cas d'erreur, réaffichage du formulaire avec les messages.

## 4. Les routes

**Fichier : `membres/urls.py`** (modifié)

```python
from django.urls import path

from . import views

app_name = "membres"

urlpatterns = [
    path("", views.index, name="index"),
    path("ajouter/", views.ajouter, name="ajouter"),
    path("<int:membre_id>/", views.detail, name="detail"),
    path("<int:membre_id>/modifier/", views.modifier, name="modifier"),
    path("<int:membre_id>/supprimer/", views.supprimer, name="supprimer"),
]
```

## 5. Le template maître

**Fichier : `templates/base.html`** (nouveau)

```django
{% load static %}
<!doctype html>
<html lang="fr">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>{% block title %}Gestion des utilisateurs{% endblock %}</title>
    <link rel="icon" href="{% static 'images/logo.svg' %}" type="image/svg+xml">
    <link rel="stylesheet" href="{% static 'css/style.css' %}">
</head>
<body>
    <header class="entete">
        <a class="marque" href="{% url 'membres:index' %}">
            <img src="{% static 'images/logo.svg' %}" alt="" width="42" height="42">
            <span>Gestion des utilisateurs</span>
        </a>
        <nav class="navigation" aria-label="Navigation principale">
            <a href="{% url 'membres:index' %}">Membres</a>
            <a href="{% url 'membres:ajouter' %}">Ajouter</a>
            <a href="{% url 'admin:index' %}">Administration</a>
        </nav>
    </header>

    <main class="conteneur">
        {% include "partials/_messages.html" %}

        {% block content %}{% endblock %}
    </main>

    <footer class="pied">
        <p>Cours Django — gestion des utilisateurs avec MySQL.</p>
    </footer>
</body>
</html>
```

Les blocs `{% block title %}` et `{% block content %}` seront remplis par les
templates enfants.

Le lien vers la vue de test sera ajouté au chapitre 12, en même temps que la
route. Les fichiers statiques seront créés au chapitre 17 ; en attendant, la page
fonctionne sans style.

## 6. La fiche détaillée

**Fichier : `templates/membres/details.html`** (nouveau)

```django
{% extends "base.html" %}

{% block title %}{{ membre.prenom }} {{ membre.nom }}{% endblock %}

{% block content %}
<p class="fil-ariane">
    <a href="{% url 'membres:index' %}">Membres</a> / {{ membre.prenom }} {{ membre.nom }}
</p>

<h1>{{ membre.prenom }} {{ membre.nom }}</h1>
<p>{{ membre.get_role_display }}</p>

<dl>
    <dt>E-mail</dt>
    <dd><a href="mailto:{{ membre.email }}">{{ membre.email }}</a></dd>

    <dt>Téléphone</dt>
    <dd>{{ membre.telephone|default:"Non renseigné" }}</dd>

    <dt>Statut</dt>
    <dd>{% if membre.actif %}Actif{% else %}Inactif{% endif %}</dd>

    <dt>Inscription</dt>
    <dd>{{ membre.date_inscription|date:"d/m/Y" }}</dd>

    <dt>Dernière modification</dt>
    <dd>{{ membre.date_modification|date:"d/m/Y à H:i" }}</dd>
</dl>

<a href="{% url 'membres:modifier' membre.pk %}">Modifier</a>
<a href="{% url 'membres:supprimer' membre.pk %}">Supprimer</a>
<a href="{% url 'membres:index' %}">Retour à la liste</a>
{% endblock %}
```

## 7. Le formulaire

**Fichier : `templates/membres/formulaire.html`** (nouveau)

```django
{% extends "base.html" %}

{% block title %}{{ titre }}{% endblock %}

{% block content %}
<h1>{{ titre }}</h1>

<form method="post" novalidate>
    {% csrf_token %}

    {% if form.non_field_errors %}
        <div class="erreurs">{{ form.non_field_errors }}</div>
    {% endif %}

    {{ form.as_p }}

    <button type="submit">{{ bouton }}</button>
    <a href="{% url 'membres:index' %}">Annuler</a>
</form>
{% endblock %}
```

`{% csrf_token %}` est obligatoire pour tout formulaire POST. Sans lui, Django
renvoie une erreur 403.

`form.as_p` affiche chaque champ dans un paragraphe avec son label et ses
erreurs. On peut aussi rendre les champs un par un avec `form.prenom`.

## 8. La confirmation de suppression

**Fichier : `templates/membres/confirmer_suppression.html`** (nouveau)

```django
{% extends "base.html" %}

{% block title %}Supprimer {{ membre }}{% endblock %}

{% block content %}
<h1>Supprimer {{ membre.prenom }} {{ membre.nom }} ?</h1>
<p>Cette action supprime définitivement la fiche.</p>

<form method="post">
    {% csrf_token %}
    <button type="submit">Supprimer définitivement</button>
    <a href="{% url 'membres:detail' membre.pk %}">Annuler</a>
</form>
{% endblock %}
```

La suppression n'a lieu qu'en POST. Un simple lien GET n'efface rien : c'est une
protection contre les suppressions accidentelles et les requêtes forgées.

## 9. Adapter l'index

**Fichier : `templates/membres/index.html`** (modifié)

```django
{% extends "base.html" %}

{% block title %}Membres{% endblock %}

{% block content %}
<h1>{{ titre }}</h1>
<p>{{ total }} membre{{ total|pluralize }} enregistré{{ total|pluralize }}.</p>

<a href="{% url 'membres:ajouter' %}">Ajouter un membre</a>

<table>
    <thead>
        <tr>
            <th>Membre</th>
            <th>E-mail</th>
            <th>Rôle</th>
            <th>Statut</th>
            <th>Actions</th>
        </tr>
    </thead>
    <tbody>
        {% for membre in membres %}
            <tr>
                <td>
                    <a href="{% url 'membres:detail' membre.pk %}">
                        {{ membre.prenom }} {{ membre.nom }}
                    </a>
                </td>
                <td>{{ membre.email }}</td>
                <td>{{ membre.get_role_display }}</td>
                <td>{% if membre.actif %}Actif{% else %}Inactif{% endif %}</td>
                <td>
                    <a href="{% url 'membres:detail' membre.pk %}">Voir</a>
                    <a href="{% url 'membres:modifier' membre.pk %}">Modifier</a>
                    <a href="{% url 'membres:supprimer' membre.pk %}">Supprimer</a>
                </td>
            </tr>
        {% empty %}
            <tr><td colspan="5">Aucun membre enregistré.</td></tr>
        {% endfor %}
    </tbody>
</table>
{% endblock %}
```

## 10. Tester le parcours

```bash
python manage.py runserver
```

1. Ouvrir <http://127.0.0.1:8000/>.
2. Cliquer sur **Ajouter un membre**.
3. Saisir un prénom, un nom et un e-mail.
4. Valider : la fiche du nouveau membre s'affiche.
5. Cliquer sur **Modifier**, changer le téléphone, enregistrer.
6. Cliquer sur **Supprimer**, confirmer.
7. Vérifier le retour à la liste et le message de succès.

**Résultat attendu**

```text
Alice Martin a été ajouté.
Alice Martin a été modifié.
Alice Martin a été supprimé.
```

Le message peut varier selon le membre.

## 11. Tester les erreurs

- Envoyer un e-mail déjà utilisé : le formulaire affiche
  « Un membre utilise déjà cette adresse e-mail. ».
- Laisser le prénom vide : le champ est signalé comme obligatoire.
- Ouvrir `/99999/` : la page 404 s'affiche.
- Envoyer un formulaire sans jeton CSRF : erreur 403.

## Vérifier dans le navigateur

1. Créer un membre.
2. Vérifier qu'il apparaît dans la liste.
3. Ouvrir sa fiche.
4. Modifier une valeur et vérifier la date de modification.
5. Supprimer et vérifier qu'il disparaît.
6. Revenir en arrière avec le bouton du navigateur : la suppression ne doit pas
   se rejouer.

## Points clés

- `get_object_or_404` simplifie la gestion des identifiants absents.
- Un `ModelForm` génère les champs depuis le modèle.
- `{% csrf_token %}` protège les formulaires POST.
- Après un POST réussi, rediriger pour éviter les doublons.
- `{% extends %}` et `{% block %}` évitent de répéter le HTML.
- Une suppression se confirme en POST.

---

Précédent : [Afficher les données](10-afficher-donnees.md) | Suivant : [Index, 404 et vue de test](12-index-404-test.md)
