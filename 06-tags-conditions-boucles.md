# Chapitre 06 — Tags, conditions, boucles et include

## Projet fil rouge — où en est-on ?

On enrichit le template avec les balises Django. À la fin de ce chapitre :

```text
DJANGO/
├── templates/
│   ├── membres/
│   │   └── index.html          ← [MODIFIÉ]
│   └── partials/
│       └── _messages.html      ← [NOUVEAU]
└── membres/views.py            ← [MODIFIÉ]
```

---

## Objectifs

- Utiliser `{% if %}`, `{% elif %}` et `{% else %}`.
- Parcourir une liste avec `{% for %}`.
- Gérer une liste vide avec `{% empty %}`.
- Construire des liens avec `{% url %}`.
- Réutiliser un fragment avec `{% include %}`.
- Écrire des commentaires de template.

---

## 1. Préparer des données de démonstration

**Fichier : `membres/views.py`** (modifié)

```python
from django.shortcuts import render


def index(request):
    """Page d'accueil avec une liste temporaire."""
    contexte = {
        "titre": "Gestion des membres",
        "membres": [
            {"pk": 1, "prenom": "Alice", "nom": "Martin", "role": "Administratrice", "actif": True},
            {"pk": 2, "prenom": "Bob", "nom": "Bernard", "role": "Éditeur", "actif": True},
            {"pk": 3, "prenom": "Chloé", "nom": "Dubois", "role": "Utilisatrice", "actif": False},
        ],
    }
    return render(request, "membres/index.html", contexte)
```

Cette liste sera remplacée par un QuerySet au chapitre 10.

## 2. Les conditions

```django
{% if membre.actif %}
    <span class="badge badge-actif">Actif</span>
{% else %}
    <span class="badge badge-inactif">Inactif</span>
{% endif %}
```

Opérateurs disponibles :

- comparaison : `==`, `!=`, `<`, `>`, `<=`, `>=` ;
- logique : `and`, `or`, `not` ;
- appartenance : `in`, `not in` ;
- tests : `is`, `is not`.

```django
{% if membre.role == "Administrateur" %}
    Accès complet
{% elif membre.role == "Éditeur" %}
    Accès limité
{% else %}
    Accès lecture
{% endif %}
```

## 3. Les boucles

```django
<ul>
{% for membre in membres %}
    <li>{{ membre.prenom }} {{ membre.nom }}</li>
{% empty %}
    <li>Aucun membre enregistré.</li>
{% endfor %}
</ul>
```

`{% empty %}` s'affiche si la liste est vide. C'est plus propre qu'un `{% if %}`
autour de la boucle.

### Les variables de boucle

| Variable | Valeur |
|----------|--------|
| `forloop.counter` | numéro courant, à partir de 1 |
| `forloop.counter0` | numéro courant, à partir de 0 |
| `forloop.first` | vrai au premier tour |
| `forloop.last` | vrai au dernier tour |
| `forloop.parentloop` | boucle externe, dans une boucle imbriquée |

```django
{% for membre in membres %}
    <p>{{ forloop.counter }}. {{ membre.prenom }} {{ membre.nom }}</p>
{% endfor %}
```

## 4. Les liens avec url

```django
<a href="{% url 'membres:detail' membre.pk %}">
    {{ membre.prenom }} {{ membre.nom }}
</a>
```

`{% url %}` utilise le nom de route et les arguments. Si la route change, le
lien reste correct.

## 5. Le partial de messages

**Fichier : `templates/partials/_messages.html`** (nouveau)

```django
{% if messages %}
    <ul class="messages">
        {% for message in messages %}
            <li class="message message-{{ message.tags }}">{{ message }}</li>
        {% endfor %}
    </ul>
{% endif %}
```

On l'inclut dans un template :

```django
{% include "partials/_messages.html" %}
```

Le fichier inclus reçoit le contexte courant. Pour limiter les variables :

```django
{% include "partials/_messages.html" only %}
```

Pour transmettre une valeur précise :

```django
{% include "partials/_messages.html" with titre="Messages" %}
```

## 6. La page complète

**Fichier : `templates/membres/index.html`** (modifié)

```django
<!doctype html>
<html lang="fr">
<head>
    <meta charset="utf-8">
    <title>{{ titre }}</title>
</head>
<body>
    {% include "partials/_messages.html" %}

    <h1>{{ titre }}</h1>

    {% if membres %}
        <ul>
        {% for membre in membres %}
            <li>
                <a href="{% url 'membres:detail' membre.pk %}">
                    {{ membre.prenom }} {{ membre.nom }}
                </a>
                — {{ membre.role }}
                {% if membre.actif %}
                    <span class="badge badge-actif">Actif</span>
                {% else %}
                    <span class="badge badge-inactif">Inactif</span>
                {% endif %}
            </li>
        {% endfor %}
        </ul>
    {% else %}
        <p>Aucun membre enregistré.</p>
    {% endif %}

    {% comment %}
        Le lien d'ajout sera ajouté quand la vue existera.
    {% endcomment %}
</body>
</html>
```

## 7. Tester

```bash
python manage.py runserver
```

Ouvrir <http://127.0.0.1:8000/>.

**Résultat attendu**

```text
1. Alice Martin — Administratrice  Actif
2. Bob Bernard — Éditeur           Actif
3. Chloé Dubois — Utilisatrice     Inactif
```

Les liens pointent vers `/1/`, `/2/`, `/3/`.

## 8. Erreurs courantes

| Erreur | Cause |
|--------|-------|
| `TemplateSyntaxError` | balise non fermée |
| `NoReverseMatch` | nom de route ou argument incorrect |
| boucle vide | nom de variable différent du contexte |
| include introuvable | chemin du partial incorrect |

Une balise `{% if %}` doit toujours être fermée par `{% endif %}`. Une boucle
`{% for %}` se ferme par `{% endfor %}`.

## Vérifier dans le navigateur

1. Recharger la page : les trois membres apparaissent.
2. Cliquer sur un nom : la route `/1/` s'ouvre.
3. Vider la liste dans la vue et recharger : le message « Aucun membre » apparaît.
4. Remettre les données.

## Points clés

- `{% if %}` / `{% elif %}` / `{% else %}` contrôlent l'affichage.
- `{% for %}` parcourt une liste.
- `{% empty %}` gère le cas d'une liste vide.
- `{% url %}` construit les liens à partir des noms de routes.
- `{% include %}` réutilise un fragment de template.
- `{% comment %}` masque un bloc sans l'afficher.

---

Précédent : [Templates et variables](05-templates-variables.md) | Suivant : [Modèles](07-modeles.md)
