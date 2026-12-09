# Chapitre 13 — Admin et utilisateurs

## Projet fil rouge — où en est-on ?

On active l'administration et on crée un compte administrateur. À la fin de ce
chapitre :

```text
DJANGO/
└── membres/
    └── admin.py       ← [MODIFIÉ]
```

---

## Objectifs

- Créer un superutilisateur.
- Se connecter à l'administration.
- Enregistrer le modèle `Membre`.
- Ajouter, modifier et supprimer des membres depuis l'admin.
- Comprendre les comptes et les permissions.

---

## 1. L'administration Django

L'admin est une application intégrée. Elle lit les modèles enregistrés et génère
automatiquement des écrans de gestion.

URL : <http://127.0.0.1:8000/admin/>.

Elle est déjà branchée dans `config/urls.py` :

```python
path("admin/", admin.site.urls),
```

## 2. Créer un superutilisateur

```bash
python manage.py createsuperuser
```

Django demande :

```text
Username: admin
Email address: admin@example.com
Password:
Password (again):
Superuser created successfully.
```

Le mot de passe n'est pas affiché pendant la saisie. Utiliser un mot de passe
solide, même en développement.

## 3. Se connecter

1. Ouvrir <http://127.0.0.1:8000/admin/>.
2. Saisir le nom d'utilisateur et le mot de passe.
3. Valider.

**Résultat attendu** : le tableau de bord de l'administration, avec les groupes
et les utilisateurs.

## 4. Enregistrer le modèle

Sans enregistrement, `Membre` n'apparaît pas dans l'admin.

**Fichier : `membres/admin.py`** (modifié)

```python
from django.contrib import admin

from .models import Membre


@admin.register(Membre)
class MembreAdmin(admin.ModelAdmin):
    """Configuration minimale de l'administration des membres."""

    pass
```

Le décorateur `@admin.register(Membre)` enregistre le modèle et sa configuration.

## 5. Vérifier l'écran

Recharger <http://127.0.0.1:8000/admin/>.

**Résultat attendu** : une section « Membres » apparaît. Cliquer dessus affiche la
liste des membres.

Les colonnes par défaut affichent `__str__`, c'est-à-dire « Prénom Nom ».

## 6. Ajouter un membre dans l'admin

1. Cliquer sur **Ajouter membre**.
2. Remplir les champs.
3. Cliquer sur **Enregistrer**.

**Résultat attendu** : le membre apparaît dans la liste et dans l'application
publique.

L'admin utilise les mêmes modèles et la même base que le site. Il n'y a pas de
copie de données.

## 7. Modifier et supprimer

- Cliquer sur un membre pour ouvrir sa fiche.
- Modifier un champ puis enregistrer.
- Sélectionner un membre dans la liste et choisir **Supprimer les membres
  sélectionnés**.

La suppression demande confirmation.

## 8. Les comptes et les permissions

Django distingue :

- **superutilisateur** : tous les droits, y compris gérer les utilisateurs ;
- **staff** : accès à l'admin, avec des permissions limitées ;
- **utilisateur normal** : aucun accès à l'admin par défaut.

Les permissions sont générées par modèle : ajouter, modifier, supprimer,
consulter.

Pour un vrai projet, créer un compte admin nominatif plutôt que partager le
compte `admin`.

## 9. Changer le mot de passe

Dans l'admin :

1. Cliquer sur le compte en haut à droite.
2. **Changer le mot de passe**.
3. Saisir l'ancien et le nouveau mot de passe.

Ou en ligne de commande :

```bash
python manage.py changepassword admin
```

## 10. Désactiver un compte

Un utilisateur Django possède `is_active`. Un compte inactif ne peut plus se
connecter, mais ses données restent.

Dans l'admin, ouvrir l'utilisateur et décocher **Actif**.

## 11. Erreurs courantes

| Erreur | Cause |
|--------|-------|
| page de connexion en boucle | mauvais identifiants |
| modèle absent | non enregistré dans `admin.py` |
| `403 CSRF` | formulaire sans jeton ou cookies bloqués |
| `OperationalError` | migrations non appliquées |

## Vérifier dans le navigateur

1. Ouvrir `/admin/`.
2. Se connecter.
3. Vérifier la section **Membres**.
4. Ajouter un membre.
5. Ouvrir la page publique et vérifier qu'il apparaît.
6. Modifier puis supprimer le membre depuis l'admin.

## Points clés

- L'admin est fourni par Django et protégé par authentification.
- `createsuperuser` crée un compte complet.
- `admin.site.register` ou `@admin.register` rend un modèle visible.
- L'admin et le site partagent la même base.
- Les permissions sont générées par modèle.

---

Précédent : [Index, 404 et vue de test](12-index-404-test.md) | Suivant : [Inscription, connexion et compte](14-authentification.md)
