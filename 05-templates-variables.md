# Chapitre 05 — Templates et variables

## Projet fil rouge — où en est-on ?

On remplace le HTML écrit dans les vues par un template. À la fin de ce
chapitre :

```text
DJANGO/
├── templates/
│   └── membres/
│       └── index.html      ← [NOUVEAU]
├── config/settings.py      ← [MODIFIÉ]
└── membres/views.py        ← [MODIFIÉ]
```

---

## Objectifs

- Configurer le dossier des templates.
- Passer un contexte à un template.
- Afficher des variables.
- Utiliser des filtres.
- Comprendre l'échappement automatique.

---

## 1. Activer le dossier des templates

**Fichier : `config/settings.py`** (modifié)

```python
TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]
```

`BASE_DIR / "templates"` est le dossier commun aux applications. Les templates
propres à une application peuvent aussi vivre dans `membres/templates/`.

## 2. Créer le template

**Fichier : `templates/membres/index.html`** (nouveau)

```django
<!doctype html>
<html lang="fr">
<head>
    <meta charset="utf-8">
    <title>{{ titre }}</title>
</head>
<body>
    <h1>{{ titre }}</h1>
    <p>{{ description }}</p>
    <p>{{ nombre_membres }} membre{{ nombre_membres|pluralize }}</p>
    <p>Dernière mise à jour : {{ date|date:"d/m/Y à H:i" }}</p>
</body>
</html>
```

## 3. Passer un contexte depuis la vue

**Fichier : `membres/views.py`** (modifié)

```python
from django.shortcuts import render
from django.utils import timezone


def index(request):
    """Page d'accueil avec un contexte simple."""
    contexte = {
        "titre": "Gestion des membres",
        "description": "Bienvenue dans l'application de gestion des utilisateurs.",
        "nombre_membres": 4,
        "date": timezone.now(),
    }
    return render(request, "membres/index.html", contexte)
```

`render()` combine trois éléments :

1. la requête ;
2. le chemin du template ;
3. le contexte, un dictionnaire de valeurs.

## 4. La syntaxe des variables

Une variable s'affiche avec des doubles accolades :

```django
{{ titre }}
```

Django cherche dans le contexte :

1. la clé `titre` ;
2. un attribut `titre` ;
3. un élément de dictionnaire `titre` ;
4. une méthode `titre()` sans argument.

Exemple avec un objet :

```django
{{ membre.prenom }}
{{ membre.email }}
```

## 5. Les filtres

Un filtre transforme une valeur avec une barre verticale :

```django
{{ titre|upper }}
{{ description|default:"Aucune description" }}
{{ nombre_membres|pluralize }}
{{ date|date:"d/m/Y" }}
```

Filtres utiles :

| Filtre | Rôle |
|--------|------|
| `default` | valeur de remplacement si vide |
| `date` | formate une date |
| `length` | nombre d'éléments |
| `upper` | majuscules |
| `lower` | minuscules |
| `urlencode` | encode pour une URL |
| `pluralize` | ajoute un `s` au pluriel |
| `truncatechars` | coupe un texte |

On peut chaîner les filtres :

```django
{{ description|default:"Non renseigné"|upper }}
```

## 6. Balises et variables

- `{{ ... }}` affiche une valeur.
- `{% ... %}` exécute une balise : `if`, `for`, `url`, `block`, etc.

Les balises sont étudiées au chapitre suivant.

## 7. Échappement automatique

Django échappe le HTML des variables par défaut :

```python
contexte = {"texte": "<script>alert('xss')</script>"}
```

```django
{{ texte }}
```

**Résultat attendu** : le script s'affiche comme du texte, il n'est pas exécuté.

Pour insérer du HTML de confiance, on utilise `|safe`. À éviter avec des données
utilisateur.

## 8. Tester

```bash
python manage.py runserver
```

Ouvrir <http://127.0.0.1:8000/>.

**Résultat attendu**

```text
Gestion des membres
Bienvenue dans l'application de gestion des utilisateurs.
4 membres
Dernière mise à jour : 09/12/2026 à 14:30
```

La date dépend du moment de l'affichage.

## 9. Erreur courante

```text
TemplateDoesNotExist
```

Vérifier :

- le fichier existe dans `templates/membres/index.html` ;
- `DIRS` contient `BASE_DIR / "templates"` ;
- le chemin passé à `render()` est exact.

## Vérifier dans le navigateur

1. Recharger <http://127.0.0.1:8000/>.
2. Vérifier le titre de l'onglet.
3. Modifier `nombre_membres` dans la vue et recharger.
4. Vérifier que la valeur change sans toucher au HTML.

## Points clés

- Les templates vivent dans `templates/` ou dans l'application.
- `render(request, template, contexte)` affiche un template.
- `{{ variable }}` affiche une valeur.
- Les filtres transforment les valeurs avec `|`.
- Django échappe le HTML par défaut.
- `TemplateDoesNotExist` vient presque toujours d'un chemin incorrect.

---

Précédent : [Vues et URLs](04-vues-et-urls.md) | Suivant : [Tags, conditions, boucles et include](06-tags-conditions-boucles.md)
