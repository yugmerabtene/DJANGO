# Chapitre 08 — Insérer, modifier et supprimer des données

## Projet fil rouge — où en est-on ?

Le modèle existe. On apprend à le manipuler avec l'ORM dans le shell Django.
Aucun fichier n'est encore modifié.

```text
DJANGO/
└── membres/
    └── models.py        ← modèle Membre disponible
```

---

## Objectifs

- Créer des objets avec l'ORM.
- Lire, filtrer et trier.
- Modifier un objet.
- Supprimer un objet.
- Comprendre `get`, `filter` et les exceptions.

---

## 1. Ouvrir le shell

```bash
python manage.py shell
```

Toutes les commandes suivantes s'exécutent dans ce shell.

Importer le modèle :

```python
from membres.models import Membre
```

## 2. Insérer un objet

### Méthode 1 : constructeur puis save

```python
membre = Membre(
    prenom="Alice",
    nom="Martin",
    email="alice.martin@example.com",
)
membre.save()

print(membre.pk)
```

**Résultat attendu**

```text
1
```

`save()` exécute l'`INSERT` et remplit `membre.pk`.

### Méthode 2 : objects.create

```python
bob = Membre.objects.create(
    prenom="Bob",
    nom="Bernard",
    email="bob.bernard@example.com",
)
```

`create()` construit et enregistre en une seule étape.

### Méthode 3 : get_or_create

```python
membre, cree = Membre.objects.get_or_create(
    email="chloe.dubois@example.com",
    defaults={"prenom": "Chloé", "nom": "Dubois"},
)

print(cree)
```

**Résultat attendu**

```text
True
```

Si l'e-mail existe déjà, `cree` vaut `False` et l'objet existant est renvoyé.

## 3. Lire les objets

### Tous les objets

```python
Membre.objects.all()
```

### Un objet précis

```python
Membre.objects.get(pk=1)
Membre.objects.get(email="alice.martin@example.com")
```

`get()` lève une exception si aucun objet ou plusieurs objets correspondent :

- `Membre.DoesNotExist` ;
- `Membre.MultipleObjectsReturned`.

Pour éviter l'exception, utiliser `filter().first()`.

### Filtrer

```python
Membre.objects.filter(nom="Martin")
Membre.objects.filter(nom__icontains="mar")
Membre.objects.exclude(nom="Martin")
```

Les doubles underscores expriment les opérations :

- `__icontains` : contient, insensible à la casse ;
- `__startswith` : commence par ;
- `__gt`, `__gte`, `__lt`, `__lte` : comparaisons ;
- `__in` : appartient à une liste.

### Compter

```python
Membre.objects.count()
```

### Trier

```python
Membre.objects.order_by("nom")
Membre.objects.order_by("-date_inscription")
```

Le signe `-` inverse l'ordre.

## 4. Modifier un objet

```python
membre = Membre.objects.get(pk=1)
membre.nom = "Durand"
membre.save()

print(membre.nom)
```

**Résultat attendu**

```text
Durand
```

### Mise à jour en masse

```python
Membre.objects.filter(nom="Durand").update(nom="Martin")
```

`update()` ne déclenche pas `save()` et ne met pas à jour `auto_now` sur chaque
objet. Utiliser `save()` quand les dates automatiques comptent.

### update_or_create

```python
Membre.objects.update_or_create(
    email="alice.martin@example.com",
    defaults={"prenom": "Alice", "nom": "Martin"},
)
```

## 5. Supprimer un objet

```python
membre = Membre.objects.get(pk=2)
membre.delete()
```

`delete()` renvoie un tuple :

```python
(1, {"membres.Membre": 1})
```

Le premier nombre indique le total d'objets supprimés.

### Suppression en masse

```python
Membre.objects.filter(nom="Bernard").delete()
```

## 6. Le cas des doublons

`email` est unique. Ce code lève `IntegrityError` :

```python
Membre.objects.create(
    prenom="Alice",
    nom="Bis",
    email="alice.martin@example.com",
)
```

**Résultat attendu**

```text
IntegrityError: UNIQUE constraint failed: membres_membre.email
```

La validation du formulaire (chapitre 10) intercepte ce cas avant l'erreur SQL.

## 7. Vérifier les données

```python
for membre in Membre.objects.all():
    print(membre.pk, membre, membre.date_inscription)
```

**Résultat attendu**

```text
1 Alice Martin 2026-12-09
3 Chloé Dubois 2026-12-09
```

Les identifiants peuvent varier après des suppressions.

## 8. Quitter le shell

```python
exit()
```

## Vérifier dans le navigateur

Le CRUD n'a pas encore d'écran. Vérifier avec le shell :

```bash
python manage.py shell
```

```python
from membres.models import Membre
Membre.objects.count()
```

Le nombre doit correspondre aux objets créés.

## Points clés

- `save()` insère ou met à jour un objet.
- `objects.create()` insère en une étape.
- `get()` attend exactement un objet.
- `filter()` renvoie un QuerySet.
- `update()` modifie en masse sans `save()`.
- `delete()` supprime et renvoie un tuple.
- L'unicité de l'e-mail est garantie par la base.

---

Précédent : [Modèles](07-modeles.md) | Suivant : [Modifier un modèle](09-modifier-modele.md)
