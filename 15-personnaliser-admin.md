# Chapitre 15 — Personnaliser l'admin

## Projet fil rouge — où en est-on ?

On configure l'administration pour gérer les membres efficacement. À la fin de ce
chapitre :

```text
DJANGO/
└── membres/
    └── admin.py       ← [MODIFIÉ]
```

---

## Objectifs

- Choisir les colonnes affichées.
- Ajouter des filtres et une recherche.
- Rendre un champ modifiable dans la liste.
- Ajouter des actions groupées.
- Organiser le formulaire en sections.
- Protéger les champs calculés.

---

## 1. La configuration complète

**Fichier : `membres/admin.py`** (modifié)

```python
from django.contrib import admin

from .models import Membre


@admin.register(Membre)
class MembreAdmin(admin.ModelAdmin):
    """Configure l'affichage et les actions sur les membres."""

    list_display = ("prenom", "nom", "email", "role", "actif", "date_inscription")
    list_display_links = ("prenom", "nom")
    list_filter = ("actif", "role", "date_inscription")
    list_editable = ("actif",)
    search_fields = ("prenom", "nom", "email")
    ordering = ("nom", "prenom")
    readonly_fields = ("date_inscription", "date_modification")
    actions = ("activer_membres", "desactiver_membres")
    fieldsets = (
        ("Identité", {"fields": ("prenom", "nom", "email", "telephone")}),
        ("Compte", {"fields": ("role", "actif")}),
        ("Dates", {"fields": ("date_inscription", "date_modification")}),
    )

    @admin.action(description="Activer les membres sélectionnés")
    def activer_membres(self, request, queryset):
        """Active les comptes sélectionnés."""
        nombre = queryset.update(actif=True)
        self.message_user(request, f"{nombre} membre(s) activé(s).")

    @admin.action(description="Désactiver les membres sélectionnés")
    def desactiver_membres(self, request, queryset):
        """Désactive les comptes sélectionnés."""
        nombre = queryset.update(actif=False)
        self.message_user(request, f"{nombre} membre(s) désactivé(s).")
```

![Parcours dans l'administration Django](static/images/admin.svg)

## 2. list_display

```python
list_display = ("prenom", "nom", "email", "role", "actif", "date_inscription")
```

Affiche les colonnes choisies dans la liste. Sans cette option, Django affiche
uniquement `__str__`.

On peut aussi afficher une méthode calculée :

```python
@admin.display(description="Nom complet", ordering="nom")
def nom_complet(self, obj):
    return f"{obj.prenom} {obj.nom}"
```

Puis ajouter `"nom_complet"` à `list_display`.

## 3. list_display_links

```python
list_display_links = ("prenom", "nom")
```

Choisit les colonnes cliquables qui ouvrent la fiche. Sans cette option, la
première colonne est cliquable par défaut.

## 4. list_filter

```python
list_filter = ("actif", "role", "date_inscription")
```

Ajoute des filtres dans la colonne de droite :

- actif / inactif ;
- rôle ;
- date d'inscription.

Django crée les filtres à partir des types de champs.

## 5. list_editable

```python
list_editable = ("actif",)
```

Permet de cocher ou décocher `actif` directement dans la liste, puis
d'enregistrer.

Un champ de `list_editable` ne peut pas être aussi dans `list_display_links`.

## 6. search_fields

```python
search_fields = ("prenom", "nom", "email")
```

Ajoute une barre de recherche. Les recherches utilisent `icontains` par défaut.

## 7. readonly_fields

```python
readonly_fields = ("date_inscription", "date_modification")
```

Les dates automatiques ne doivent pas être modifiées à la main. Elles
apparaissent en lecture seule.

## 8. fieldsets

```python
fieldsets = (
    ("Identité", {"fields": ("prenom", "nom", "email", "telephone")}),
    ("Compte", {"fields": ("role", "actif")}),
    ("Dates", {"fields": ("date_inscription", "date_modification")}),
)
```

Organise le formulaire en sections repliables. Sans `fieldsets`, Django affiche
les champs à la suite.

## 9. Les actions

```python
actions = ("activer_membres", "desactiver_membres")
```

Une action s'applique à une sélection.

```python
@admin.action(description="Activer les membres sélectionnés")
def activer_membres(self, request, queryset):
    nombre = queryset.update(actif=True)
    self.message_user(request, f"{nombre} membre(s) activé(s).")
```

`queryset.update()` modifie toutes les lignes en une requête SQL. C'est efficace
pour une action de masse.

`self.message_user()` affiche un message de confirmation dans l'admin.

## 10. Tester

1. Ouvrir <http://127.0.0.1:8000/admin/>.
2. Ouvrir **Membres**.
3. Trier par nom.
4. Filtrer par rôle.
5. Rechercher `alice`.
6. Cocher un membre et choisir **Désactiver les membres sélectionnés**.
7. Vérifier le message et le statut.

**Résultat attendu** : la liste affiche les colonnes configurées, les filtres
fonctionnent et l'action met à jour le statut.

## 11. Erreurs courantes

| Erreur | Cause |
|--------|-------|
| `admin.E012` | champ en double dans `fieldsets` |
| `admin.E013` | champ inconnu dans `fieldsets` |
| `admin.E040` | `list_editable` et `list_display_links` se chevauchent |
| action absente | méthode non listée dans `actions` |

Lire le message d'erreur de `python manage.py check` : il indique le champ exact.

## Vérifier dans le navigateur

1. Recharger la liste des membres.
2. Vérifier les colonnes.
3. Utiliser chaque filtre.
4. Tester la recherche.
5. Sélectionner plusieurs membres et exécuter une action.
6. Ouvrir une fiche et vérifier les sections et les dates en lecture seule.

## Points clés

- `list_display` choisit les colonnes.
- `list_filter` et `search_fields` accélèrent la recherche.
- `list_editable` permet l'édition rapide.
- `readonly_fields` protège les champs automatiques.
- `fieldsets` organise le formulaire.
- Les actions groupées utilisent un QuerySet.

---

Précédent : [Inscription, connexion et compte](14-authentification.md) | Suivant : [QuerySets](16-querysets.md)
