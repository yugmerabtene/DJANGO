# Chapitre 10 — Afficher les données

## Projet fil rouge — où en est-on ?

On remplace la liste temporaire par les membres de la base. À la fin de ce
chapitre :

```text
DJANGO/
├── membres/views.py                 ← [MODIFIÉ]
└── templates/membres/index.html     ← [MODIFIÉ]
```

---

## Objectifs

- Interroger le modèle depuis une vue.
- Transmettre un QuerySet au template.
- Afficher un tableau de données.
- Formater les dates et les libellés.
- Comprendre l'évaluation paresseuse.

---

## 1. Modifier la vue

**Fichier : `membres/views.py`** (modifié)

```python
from django.shortcuts import render

from .models import Membre


def index(request):
    """Affiche la liste des membres."""
    membres = Membre.objects.all()
    return render(
        request,
        "membres/index.html",
        {
            "titre": "Gestion des membres",
            "membres": membres,
            "total": membres.count(),
        },
    )
```

`Membre.objects.all()` renvoie un QuerySet, pas une liste Python.

## 2. Le QuerySet est paresseux

Un QuerySet ne touche pas la base tant qu'il n'est pas évalué.

```python
membres = Membre.objects.all()   # aucun SQL envoyé
print(membres)                   # évaluation -> SQL
```

L'évaluation se produit lors d'une itération, d'un `len()`, d'un `list()`, d'un
accès indexé ou de l'affichage dans un template.

`membres.count()` exécute un `SELECT COUNT(*)`. Pour afficher le total, on peut
aussi utiliser `membres|length`, mais `count()` est plus explicite.

## 3. Construire le tableau

**Fichier : `templates/membres/index.html`** (modifié)

```django
<!doctype html>
<html lang="fr">
<head>
    <meta charset="utf-8">
    <title>{{ titre }}</title>
</head>
<body>
    <h1>{{ titre }}</h1>
    <p>{{ total }} membre{{ total|pluralize }} enregistré{{ total|pluralize }}.</p>

    {% if membres %}
        <table>
            <thead>
                <tr>
                    <th>Membre</th>
                    <th>E-mail</th>
                    <th>Rôle</th>
                    <th>Inscription</th>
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
                        <td>{{ membre.date_inscription|date:"d/m/Y" }}</td>
                        <td>
                            {% if membre.actif %}
                                Actif
                            {% else %}
                                Inactif
                            {% endif %}
                        </td>
                        <td>
                            <a href="{% url 'membres:detail' membre.pk %}">Voir</a>
                        </td>
                    </tr>
                {% endfor %}
            </tbody>
        </table>
    {% else %}
        <p>Aucun membre enregistré.</p>
    {% endif %}
</body>
</html>
```

## 4. Les méthodes de modèle dans le template

```django
{{ membre.get_role_display }}
```

Django appelle automatiquement la méthode sans parenthèses. C'est autorisé pour
les méthodes sans argument.

`get_role_display()` est générée par Django grâce à `choices`.

## 5. Formater les dates

```django
{{ membre.date_inscription|date:"d/m/Y" }}
{{ membre.date_modification|date:"d/m/Y à H:i" }}
```

Quelques formats :

| Format | Exemple |
|--------|---------|
| `d/m/Y` | 09/12/2026 |
| `Y-m-d` | 2026-12-09 |
| `d F Y` | 09 décembre 2026 |
| `H:i` | 14:30 |

## 6. Créer quelques données

Dans le shell :

```bash
python manage.py shell
```

```python
from membres.models import Membre

Membre.objects.get_or_create(
    email="alice.martin@example.com",
    defaults={"prenom": "Alice", "nom": "Martin"},
)
Membre.objects.get_or_create(
    email="bob.bernard@example.com",
    defaults={"prenom": "Bob", "nom": "Bernard", "role": "editeur"},
)
Membre.objects.get_or_create(
    email="chloe.dubois@example.com",
    defaults={"prenom": "Chloé", "nom": "Dubois"},
)
exit()
```

## 7. Tester

```bash
python manage.py runserver
```

Ouvrir <http://127.0.0.1:8000/>.

**Résultat attendu**

```text
3 membres enregistrés.

Membre        E-mail                       Rôle          Inscription   Statut
Alice Martin  alice.martin@example.com     Utilisateur   09/12/2026    Actif
Bob Bernard   bob.bernard@example.com      Éditeur       09/12/2026    Actif
Chloé Dubois  chloe.dubois@example.com     Utilisateur   09/12/2026    Actif
```

L'ordre suit `Meta.ordering` : nom puis prénom.

## 8. Ajouter une action

Dans la colonne Actions, ajouter un lien de modification :

```django
<a href="{% url 'membres:modifier' membre.pk %}">Modifier</a>
```

La route `modifier` sera créée au chapitre 11. Tant qu'elle n'existe pas,
`NoReverseMatch` apparaît. Ajoutez-la au moment indiqué.

## 9. Erreurs courantes

| Erreur | Cause |
|--------|-------|
| tableau vide | base vide |
| `NoReverseMatch` | route pas encore créée |
| `FieldError` | nom de champ incorrect |
| `get_role_display` vide | champ sans `choices` |

## Vérifier dans le navigateur

1. Ouvrir la page d'accueil.
2. Vérifier le nombre de membres.
3. Cliquer sur un nom : la fiche `/1/` s'ouvre.
4. Vérifier que les dates sont au format français.
5. Vérifier que les rôles sont lisibles, pas les valeurs techniques.

## Points clés

- Une vue interroge le modèle et transmet un QuerySet.
- Un QuerySet est paresseux : le SQL part à l'évaluation.
- `count()` donne le total.
- `get_role_display()` affiche le libellé d'un choix.
- Le filtre `date` formate les dates.

---

Précédent : [Modifier un modèle](09-modifier-modele.md) | Suivant : [Détails, liens et template maître](11-details-liens-master.md)
