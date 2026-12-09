# Chapitre 07 — Modèles

## Projet fil rouge — où en est-on ?

On crée le modèle `Membre` et sa première migration. À la fin de ce chapitre :

```text
DJANGO/
└── membres/
    ├── models.py                    ← [MODIFIÉ]
    └── migrations/
        ├── __init__.py
        └── 0001_initial.py          ← [NOUVEAU]
```

---

## Objectifs

- Créer un modèle Django.
- Choisir les types de champs.
- Ajouter des contraintes.
- Générer et appliquer une migration.
- Utiliser le shell Django.

---

## 1. Un modèle, c'est quoi ?

Un modèle est une classe Python qui décrit une table SQL. Chaque attribut devient
une colonne.

```python
class Membre(models.Model):
    prenom = models.CharField(max_length=100)
```

Django crée la table, les colonnes, les index et les contraintes à partir de
cette classe.

## 2. Écrire le modèle

**Fichier : `membres/models.py`** (modifié)

```python
from django.db import models


class Membre(models.Model):
    """Représente un utilisateur enregistré dans l'application."""

    prenom = models.CharField("prénom", max_length=100)
    nom = models.CharField("nom", max_length=100)
    email = models.EmailField("adresse e-mail", unique=True)
    date_inscription = models.DateField(
        "date d'inscription",
        auto_now_add=True,
    )

    class Meta:
        verbose_name = "membre"
        verbose_name_plural = "membres"
        ordering = ["nom", "prenom"]
        indexes = [
            models.Index(fields=["nom", "prenom"]),
        ]

    def __str__(self):
        """Affiche le membre avec son nom complet."""
        return f"{self.prenom} {self.nom}"
```

## 3. Les types de champs

| Champ | Usage |
|-------|-------|
| `CharField` | texte court, avec `max_length` obligatoire |
| `TextField` | texte long |
| `EmailField` | e-mail validé |
| `IntegerField` | entier |
| `BooleanField` | vrai/faux |
| `DateField` | date |
| `DateTimeField` | date et heure |
| `ForeignKey` | relation plusieurs-à-un |

`CharField` sans `max_length` provoque une erreur de migration.

## 4. Les options utiles

- `unique=True` : interdit les doublons.
- `blank=True` : le champ peut être vide dans un formulaire.
- `null=True` : la colonne SQL accepte `NULL` (surtout pour les relations).
- `default=...` : valeur par défaut.
- `auto_now_add=True` : date fixée à la création.
- `auto_now=True` : date mise à jour à chaque `save()`.
- `choices=...` : liste de valeurs autorisées.

Pour un `CharField`, préférer `blank=True` à `null=True` : une chaîne vide est
plus simple qu'un `NULL`.

## 5. Le texte lisible

`__str__` définit l'affichage dans l'admin, le shell et les messages.

```python
def __str__(self):
    return f"{self.prenom} {self.nom}"
```

Sans cette méthode, Django affiche `Membre object (1)`.

## 6. Créer la migration

```bash
python manage.py makemigrations membres
```

**Résultat attendu**

```text
Migrations for 'membres':
  membres/migrations/0001_initial.py
    + Create model Membre
```

Django compare le modèle au fichier de migration et génère les opérations.

## 7. Appliquer la migration

```bash
python manage.py migrate
```

**Résultat attendu**

```text
Applying membres.0001_initial... OK
```

La table `membres_membre` est créée.

## 8. Vérifier dans le shell

```bash
python manage.py shell
```

```python
from membres.models import Membre

membre = Membre(prenom="Alice", nom="Martin", email="alice@example.com")
membre.save()

print(membre.pk)
print(membre.date_inscription)
print(membre)
```

**Résultat attendu**

```text
1
2026-12-09
Alice Martin
```

Quitter le shell :

```python
exit()
```

## 9. Comprendre la migration

Le fichier `0001_initial.py` contient :

- la création du modèle ;
- les champs et leurs options ;
- les index ;
- les métadonnées.

Une migration est du code Python versionné. Elle permet de recréer la base sur
une autre machine.

Ne pas modifier une migration déjà appliquée en production : créez une nouvelle
migration.

## 10. Vérifier l'état

```bash
python manage.py showmigrations membres
```

**Résultat attendu**

```text
membres
 [X] 0001_initial
```

`[X]` signifie que la migration est appliquée.

## Vérifier dans le navigateur

Le modèle n'a pas encore d'interface publique. Vérifier dans le shell :

```bash
python manage.py shell
```

```python
from membres.models import Membre
Membre.objects.count()
```

Résultat attendu : `1` si vous avez créé Alice.

## Points clés

- Un modèle Django décrit une table.
- `CharField` exige `max_length`.
- `EmailField(unique=True)` refuse les doublons.
- `auto_now_add` et `auto_now` gèrent les dates automatiquement.
- `makemigrations` prépare les changements ; `migrate` les applique.
- `__str__` améliore l'affichage dans l'admin et le shell.

---

Précédent : [Tags, conditions, boucles et include](06-tags-conditions-boucles.md) | Suivant : [Insérer, modifier et supprimer](08-crud-orm.md)
