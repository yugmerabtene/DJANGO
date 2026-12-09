# Chapitre 04 — Vues et URLs

## Projet fil rouge — où en est-on ?

On crée les premières routes de l'application. À la fin de ce chapitre :

```text
DJANGO/
├── config/
│   └── urls.py          ← [MODIFIÉ]
└── membres/
    ├── urls.py          ← [NOUVEAU]
    └── views.py         ← [MODIFIÉ]
```

---

## Objectifs

- Écrire une fonction de vue.
- Créer un routeur d'application.
- Brancher l'application dans le routeur principal.
- Utiliser un paramètre d'URL.
- Comprendre les espaces de noms.

---

## 1. Une vue, c'est quoi ?

Une vue est une fonction Python qui reçoit une requête HTTP et renvoie une
réponse HTTP.

```python
def index(request):
    return HttpResponse("Bonjour")
```

- `request` contient la méthode, les en-têtes, les paramètres et l'utilisateur.
- La valeur retournée doit être un `HttpResponse` ou un objet compatible.

## 2. Écrire les premières vues

**Fichier : `membres/views.py`** (modifié)

```python
from django.http import HttpResponse


def index(request):
    """Page d'accueil temporaire."""
    return HttpResponse("<h1>Gestion des membres</h1>")


def detail(request, membre_id):
    """Fiche temporaire d'un membre."""
    return HttpResponse(f"<h1>Membre {membre_id}</h1>")
```

À ce stade, le HTML est écrit à la main. Les templates arrivent au chapitre
suivant.

## 3. Créer les routes de l'application

**Fichier : `membres/urls.py`** (nouveau)

```python
from django.urls import path

from . import views

app_name = "membres"

urlpatterns = [
    path("", views.index, name="index"),
    path("<int:membre_id>/", views.detail, name="detail"),
]
```

Décomposons :

- `path("", ...)` correspond à la racine de l'application ;
- `<int:membre_id>` capture un entier dans la variable `membre_id` ;
- `name="detail"` donne un nom réutilisable avec `{% url %}` et `reverse()` ;
- `app_name = "membres"` crée un espace de noms : `membres:detail`.

## 4. Brancher l'application

**Fichier : `config/urls.py`** (modifié)

```python
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("membres.urls")),
]
```

`include("membres.urls")` délègue toutes les URLs non capturées par l'admin à
l'application `membres`.

## 5. Tester les routes

```bash
python manage.py runserver
```

Ouvrir :

- <http://127.0.0.1:8000/> ;
- <http://127.0.0.1:8000/42/>.

**Résultats attendus**

```text
GET /      -> 200  Gestion des membres
GET /42/   -> 200  Membre 42
```

## 6. Les convertisseurs de chemin

Django fournit plusieurs convertisseurs :

| Convertisseur | Exemple | Correspond à |
|---------------|---------|--------------|
| `str` | `<str:nom>` | texte sans `/` |
| `int` | `<int:identifiant>` | entier positif |
| `slug` | `<slug:slug>` | lettres, chiffres, tirets |
| `uuid` | `<uuid:identifiant>` | UUID |
| `path` | `<path:chemin>` | texte avec `/` |

`<int:membre_id>` refuse `abc` : Django renvoie une 404 avant même d'appeler la
vue.

## 7. Ordre des routes

Les routes sont testées dans l'ordre. Une route dynamique mal placée peut
capturer une URL réservée.

Règle pratique : placer les routes fixes avant les routes dynamiques.

```python
urlpatterns = [
    path("ajouter/", views.ajouter, name="ajouter"),
    path("<int:membre_id>/", views.detail, name="detail"),
]
```

Ici `ajouter/` ne peut pas être capturé par `<int:membre_id>/`, mais l'ordre
reste une bonne habitude.

## 8. Espaces de noms

Avec `app_name = "membres"`, les noms deviennent :

```python
reverse("membres:index")
reverse("membres:detail", args=[42])
```

Dans un template :

```django
<a href="{% url 'membres:detail' membre.pk %}">Voir</a>
```

L'espace de noms évite les collisions entre applications.

## 9. Barre oblique finale

Django ajoute une barre oblique finale par défaut. `/42` redirige vers `/42/`
si `APPEND_SLASH` est actif.

Ne pas mélanger les deux formes dans les liens : utilisez toujours les noms de
routes.

## Vérifier dans le navigateur

1. Ouvrir <http://127.0.0.1:8000/> : le titre « Gestion des membres ».
2. Ouvrir <http://127.0.0.1:8000/42/> : « Membre 42 ».
3. Ouvrir <http://127.0.0.1:8000/abc/> : erreur 404.
4. Ouvrir <http://127.0.0.1:8000/admin/> : page de connexion.

## Points clés

- Une vue reçoit `request` et renvoie une réponse.
- `path()` associe une URL à une vue.
- `<int:...>` convertit et valide un paramètre.
- `include()` branche un routeur d'application.
- `app_name` et `name` permettent d'utiliser `{% url %}`.
- L'ordre des routes compte.

---

Précédent : [Projet et application](03-projet-application.md) | Suivant : [Templates et variables](05-templates-variables.md)
