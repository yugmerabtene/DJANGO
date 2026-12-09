# Chapitre 09 — Modifier un modèle

## Projet fil rouge — où en est-on ?

On ajoute le téléphone, le rôle, le statut actif et la date de modification. À la
fin de ce chapitre :

```text
DJANGO/
└── membres/
    ├── models.py                              ← [MODIFIÉ]
    └── migrations/
        ├── 0001_initial.py
        └── 0002_telephone_role_actif_dates.py ← [NOUVEAU]
```

---

## Objectifs

- Modifier un modèle existant.
- Ajouter des champs avec valeurs par défaut.
- Créer une nouvelle migration.
- Comprendre l'évolution d'une base sans perte de données.

---

## 1. Pourquoi une nouvelle migration ?

Une migration appliquée ne doit pas être réécrite. Pour ajouter un champ, on
modifie le modèle puis on génère une **nouvelle** migration.

Règle :

- `0001_initial.py` décrit l'état initial ;
- `0002_...` décrit le changement ;
- la base applique les deux dans l'ordre.

## 2. Ajouter les champs

**Fichier : `membres/models.py`** (modifié)

```python
from django.db import models


class Membre(models.Model):
    """Représente un utilisateur enregistré dans l'application."""

    class Role(models.TextChoices):
        UTILISATEUR = "utilisateur", "Utilisateur"
        EDITEUR = "editeur", "Éditeur"
        ADMINISTRATEUR = "administrateur", "Administrateur"

    prenom = models.CharField("prénom", max_length=100)
    nom = models.CharField("nom", max_length=100)
    email = models.EmailField("adresse e-mail", unique=True)
    telephone = models.CharField("téléphone", max_length=20, blank=True)
    role = models.CharField(
        "rôle",
        max_length=20,
        choices=Role.choices,
        default=Role.UTILISATEUR,
    )
    actif = models.BooleanField("compte actif", default=True)
    date_inscription = models.DateField("date d'inscription", auto_now_add=True)
    date_modification = models.DateTimeField("dernière modification", auto_now=True)

    class Meta:
        verbose_name = "membre"
        verbose_name_plural = "membres"
        ordering = ["nom", "prenom"]
        indexes = [
            models.Index(fields=["nom", "prenom"]),
            models.Index(fields=["actif"]),
        ]

    def __str__(self):
        """Affiche le membre avec son nom complet."""
        return f"{self.prenom} {self.nom}"
```

## 3. Comprendre TextChoices

```python
class Role(models.TextChoices):
    UTILISATEUR = "utilisateur", "Utilisateur"
    EDITEUR = "editeur", "Éditeur"
    ADMINISTRATEUR = "administrateur", "Administrateur"
```

- la première valeur est stockée en base ;
- la seconde est affichée dans les formulaires et l'admin ;
- `Membre.Role.ADMINISTRATEUR` évite les chaînes magiques ;
- `get_role_display()` renvoie le libellé lisible.

## 4. Les valeurs par défaut

Les nouveaux champs sont ajoutés à une table qui peut déjà contenir des lignes.

- `role` a `default=Role.UTILISATEUR` ;
- `actif` a `default=True` ;
- `telephone` a `blank=True` ;
- `date_modification` utilise `auto_now=True`.

Pour un champ non nullable sans défaut, Django demande une valeur pendant la
migration. C'est pour cela qu'on fournit toujours un défaut réfléchi.

## 5. Générer la migration

```bash
python manage.py makemigrations membres
```

**Résultat attendu**

```text
Migrations for 'membres':
  membres/migrations/0002_telephone_role_actif_dates.py
    + Add field telephone to membre
    + Add field role to membre
    + Add field actif to membre
    + Add field date_modification to membre
    + Create index membres_mem_actif_... on field(s) ['actif']
```

Le nom exact peut varier selon la version de Django.

## 6. Vérifier avant d'appliquer

```bash
python manage.py sqlmigrate membres 0002
```

Cette commande affiche le SQL sans l'exécuter. Utile pour comprendre les
opérations et repérer les problèmes.

## 7. Appliquer

```bash
python manage.py migrate
```

**Résultat attendu**

```text
Applying membres.0002_telephone_role_actif_dates... OK
```

Les lignes existantes reçoivent les valeurs par défaut.

## 8. Tester dans le shell

```bash
python manage.py shell
```

```python
from membres.models import Membre

membre = Membre.objects.first()
print(membre.telephone)
print(membre.get_role_display())
print(membre.actif)
print(membre.date_modification)
```

**Résultat attendu**

```text

Utilisateur
True
2026-12-09 14:30:00+01:00
```

Le téléphone vide est normal pour les anciennes lignes.

## 9. Modifier une valeur

```python
membre.role = Membre.Role.ADMINISTRATEUR
membre.save()
print(membre.get_role_display())
```

**Résultat attendu**

```text
Administrateur
```

## 10. Erreurs courantes

| Erreur | Cause |
|--------|-------|
| `You are trying to add a non-nullable field` | défaut manquant |
| `No changes detected` | modèle non enregistré ou champ identique |
| migration appliquée deux fois | base et fichiers désynchronisés |
| `InconsistentMigrationHistory` | migration modifiée après application |

Ne jamais éditer une migration déjà appliquée en production. Créer une nouvelle
migration.

## Vérifier dans le navigateur

Le modèle n'a pas encore d'écran. Vérifier avec le shell :

```python
Membre.objects.values_list("email", "role", "actif")
```

Les champs doivent apparaître avec leurs valeurs.

## Points clés

- On modifie le modèle, puis on crée une nouvelle migration.
- `TextChoices` structure les valeurs d'un champ.
- Les nouveaux champs non nullables ont besoin d'un défaut.
- `sqlmigrate` montre le SQL avant application.
- Une migration appliquée ne se réécrit pas.

---

Précédent : [Insérer, modifier et supprimer](08-crud-orm.md) | Suivant : [Afficher les données](10-afficher-donnees.md)
