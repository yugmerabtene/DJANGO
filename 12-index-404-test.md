# Chapitre 12 — Index, 404 et vue de test

## Projet fil rouge — où en est-on ?

On finalise la page d'accueil avec recherche, tri et pagination, puis on ajoute
la page 404, la vue de test et la commande de données. À la fin de ce chapitre :

```text
DJANGO/
├── config/urls.py                              ← [MODIFIÉ]
├── membres/
│   ├── views.py                                ← [MODIFIÉ]
│   └── management/commands/creer_donnees.py    ← [NOUVEAU]
└── templates/
    ├── base.html                               ← [MODIFIÉ]
    ├── 404.html                                ← [NOUVEAU]
    └── membres/
        ├── index.html                          ← [MODIFIÉ]
        └── test.html                           ← [NOUVEAU]
```

---

## Objectifs

- Ajouter une recherche et un tri.
- Paginer une liste.
- Créer une page 404 personnalisée.
- Ajouter une vue de diagnostic.
- Créer une commande de données de démonstration.

---

## 1. La vue index complète

**Fichier : `membres/views.py`** (modifié)

```python
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .forms import MembreForm
from .models import Membre

TRIS = {
    "nom": ("nom", "prenom"),
    "prenom": ("prenom", "nom"),
    "recent": ("-date_inscription", "nom"),
    "role": ("role", "nom"),
}


def index(request):
    """Liste avec recherche, tri et pagination."""
    recherche = request.GET.get("q", "").strip()
    tri = request.GET.get("tri", "nom")
    if tri not in TRIS:
        tri = "nom"

    membres = Membre.objects.all()
    if recherche:
        membres = membres.filter(
            Q(prenom__icontains=recherche)
            | Q(nom__icontains=recherche)
            | Q(email__icontains=recherche)
        )

    membres = membres.order_by(*TRIS[tri])
    paginateur = Paginator(membres, 8)
    page = paginateur.get_page(request.GET.get("page"))

    return render(
        request,
        "membres/index.html",
        {
            "membres": page,
            "page_obj": page,
            "q": recherche,
            "tri": tri,
            "total": paginateur.count,
        },
    )
```

Points importants :

- `q` est nettoyé avec `strip()` ;
- `tri` est limité à une liste blanche pour éviter les erreurs ;
- `Q` combine plusieurs conditions avec `|` (OU) ;
- `Paginator(membres, 8)` affiche 8 membres par page ;
- `get_page()` accepte une page absente ou invalide et renvoie la première page ;
- `page` est iterable et expose `paginator`, `has_next`, etc.

## 2. La vue de test

**Fichier : `membres/views.py`** (ajout à la suite)

```python
def test(request):
    """Vue minimale utilisée pour vérifier le routing et le template."""
    return render(
        request,
        "membres/test.html",
        {
            "nombre": Membre.objects.count(),
            "date": timezone.now(),
        },
    )
```

Cette page ne sert pas au métier : elle confirme que la vue, l'URL et le template
fonctionnent.

## 3. La page 404

**Fichier : `membres/views.py`** (ajout à la suite)

```python
def erreur_404(request, exception=None):
    """Affiche la page 404 personnalisée."""
    return render(request, "404.html", status=404)
```

**Fichier : `config/urls.py`** (modifié)

```python
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("membres.urls")),
]

handler404 = "membres.views.erreur_404"
```

**Fichier : `templates/404.html`** (nouveau)

```django
{% extends "base.html" %}

{% block title %}Page introuvable{% endblock %}

{% block content %}
<section class="etat-vide">
    <p class="surtitre">Erreur 404</p>
    <h1>Page introuvable</h1>
    <p>La page demandée n'existe pas ou a été déplacée.</p>
    <a href="{% url 'membres:index' %}">Retour à la liste des membres</a>
</section>
{% endblock %}
```

Avec `DEBUG=True`, Django affiche sa page de débogage au lieu du template 404.
Pour voir la page personnalisée, il faut `DEBUG=False` et un `ALLOWED_HOSTS`
correct.

## 4. Le template de test

**Fichier : `templates/membres/test.html`** (nouveau)

```django
{% extends "base.html" %}

{% block title %}Vue de test{% endblock %}

{% block content %}
<h1>Vue de test</h1>

<dl>
    <dt>Nombre de membres</dt>
    <dd>{{ nombre }}</dd>

    <dt>Date du serveur</dt>
    <dd>{{ date|date:"d/m/Y à H:i:s" }}</dd>
</dl>

<a href="{% url 'membres:index' %}">Retour à la liste</a>
{% endblock %}
```

## 5. Ajouter le lien de test

**Fichier : `templates/base.html`** (modifié)

```django
<nav class="navigation" aria-label="Navigation principale">
    <a href="{% url 'membres:index' %}">Membres</a>
    <a href="{% url 'membres:ajouter' %}">Ajouter</a>
    <a href="{% url 'membres:test' %}">Test</a>
    <a href="{% url 'admin:index' %}">Administration</a>
</nav>
```

La route existe maintenant : le lien peut être ajouté sans `NoReverseMatch`.

## 6. Le template index final

**Fichier : `templates/membres/index.html`** (modifié)

```django
{% extends "base.html" %}

{% block title %}Membres — Gestion des utilisateurs{% endblock %}

{% block content %}
<section class="entete-page">
    <div>
        <p class="surtitre">Tableau de bord</p>
        <h1>Membres</h1>
        <p class="texte-doux">{{ total }} membre{{ total|pluralize }} enregistré{{ total|pluralize }}.</p>
    </div>
    <a class="bouton bouton-principal" href="{% url 'membres:ajouter' %}">Ajouter un membre</a>
</section>

<form class="barre-outils" method="get" action="{% url 'membres:index' %}">
    <label class="champ-recherche">
        <span>Rechercher</span>
        <input type="search" name="q" value="{{ q }}" placeholder="Nom, prénom ou e-mail">
    </label>
    <label>
        <span>Trier par</span>
        <select name="tri">
            <option value="nom" {% if tri == "nom" %}selected{% endif %}>Nom</option>
            <option value="prenom" {% if tri == "prenom" %}selected{% endif %}>Prénom</option>
            <option value="recent" {% if tri == "recent" %}selected{% endif %}>Inscription récente</option>
            <option value="role" {% if tri == "role" %}selected{% endif %}>Rôle</option>
        </select>
    </label>
    <button class="bouton" type="submit">Filtrer</button>
    {% if q or tri != "nom" %}
        <a class="lien-discret" href="{% url 'membres:index' %}">Réinitialiser</a>
    {% endif %}
</form>

{% if membres %}
    <div class="tableau-responsive">
        <table class="tableau">
            <thead>
                <tr>
                    <th scope="col">Membre</th>
                    <th scope="col">E-mail</th>
                    <th scope="col">Rôle</th>
                    <th scope="col">Inscription</th>
                    <th scope="col">Statut</th>
                    <th scope="col">Actions</th>
                </tr>
            </thead>
            <tbody>
                {% for membre in membres %}
                    <tr>
                        <td>
                            <a class="lien-membre" href="{% url 'membres:detail' membre.pk %}">
                                {{ membre.prenom }} {{ membre.nom }}
                            </a>
                            {% if membre.telephone %}
                                <span class="texte-doux">{{ membre.telephone }}</span>
                            {% endif %}
                        </td>
                        <td>{{ membre.email }}</td>
                        <td>{{ membre.get_role_display }}</td>
                        <td>{{ membre.date_inscription|date:"d/m/Y" }}</td>
                        <td>
                            <span class="badge {% if membre.actif %}badge-actif{% else %}badge-inactif{% endif %}">
                                {% if membre.actif %}Actif{% else %}Inactif{% endif %}
                            </span>
                        </td>
                        <td class="actions">
                            <a href="{% url 'membres:detail' membre.pk %}">Voir</a>
                            <a href="{% url 'membres:modifier' membre.pk %}">Modifier</a>
                            <a class="danger" href="{% url 'membres:supprimer' membre.pk %}">Supprimer</a>
                        </td>
                    </tr>
                {% endfor %}
            </tbody>
        </table>
    </div>

    {% if page_obj.has_other_pages %}
        <nav class="pagination" aria-label="Pagination des membres">
            {% if page_obj.has_previous %}
                <a href="?page={{ page_obj.previous_page_number }}&q={{ q|urlencode }}&tri={{ tri }}">Précédent</a>
            {% endif %}
            <span>Page {{ page_obj.number }} sur {{ page_obj.paginator.num_pages }}</span>
            {% if page_obj.has_next %}
                <a href="?page={{ page_obj.next_page_number }}&q={{ q|urlencode }}&tri={{ tri }}">Suivant</a>
            {% endif %}
        </nav>
    {% endif %}
{% else %}
    <div class="etat-vide">
        <h2>Aucun membre trouvé</h2>
        <p>Modifiez la recherche ou ajoutez un premier membre.</p>
        <a class="bouton bouton-principal" href="{% url 'membres:ajouter' %}">Ajouter un membre</a>
    </div>
{% endif %}
{% endblock %}
```

## 7. La commande de données

Créer les dossiers :

```bash
mkdir -p membres/management/commands
touch membres/management/__init__.py
touch membres/management/commands/__init__.py
```

**Fichier : `membres/management/commands/creer_donnees.py`** (nouveau)

```python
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
```

Lancer :

```bash
python manage.py creer_donnees
```

**Résultat attendu**

```text
4 membre(s) créé(s), 0 déjà présent(s).
```

Relancer la commande :

```text
0 membre(s) créé(s), 4 déjà présent(s).
```

La commande est idempotente : elle ne duplique pas les e-mails.

## 8. Tester la recherche et la pagination

Créer plus de 8 membres, puis :

- <http://127.0.0.1:8000/?q=alice> ;
- <http://127.0.0.1:8000/?tri=recent> ;
- <http://127.0.0.1:8000/?page=2>.

**Résultat attendu**

- la recherche ne garde que les membres correspondants ;
- le tri récent place les derniers inscrits en premier ;
- la page 2 affiche les membres suivants ;
- les liens de pagination conservent `q` et `tri`.

## 9. Tester la page 404

Avec `DEBUG=False` :

```bash
DJANGO_DEBUG=0 python manage.py runserver
```

Ouvrir <http://127.0.0.1:8000/page-inconnue/>.

**Résultat attendu** : la page « Page introuvable » avec le code HTTP 404.

Sous Windows PowerShell :

```powershell
$env:DJANGO_DEBUG="0"; python manage.py runserver
```

Arrêter ensuite le serveur et relancer avec `DEBUG=True` pour le développement.

## Vérifier dans le navigateur

1. Ouvrir la page d'accueil.
2. Tester une recherche vide, puis un nom.
3. Changer le tri.
4. Aller page 2 si assez de membres.
5. Ouvrir `/test/` : le nombre et la date s'affichent.
6. Ouvrir une URL inconnue avec `DEBUG=False` : la page 404 personnalisée.
7. Lancer `creer_donnees` deux fois : aucun doublon.

## Points clés

- `Q` combine des filtres avec OU.
- Une liste blanche protège le paramètre de tri.
- `Paginator` et `get_page()` gèrent la pagination.
- `handler404` branche le template 404.
- Une commande `manage.py` s'écrit dans `management/commands/`.
- `get_or_create` rend une commande idempotente.

---

Précédent : [Détails, formulaire et template maître](11-details-liens-master.md) | Suivant : [Admin et utilisateurs](13-admin-utilisateurs.md)
