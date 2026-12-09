# Chapitre 16 — QuerySets

## Projet fil rouge — où en est-on ?

La recherche et le tri utilisent déjà des QuerySets. Ce chapitre approfondit
leur fonctionnement. Aucun fichier n'est obligatoirement modifié.

```text
DJANGO/
└── membres/
    ├── models.py
    └── views.py        ← utilise filter(), Q(), order_by()
```

---

## Objectifs

- Comprendre l'évaluation paresseuse.
- Enchaîner les filtres.
- Utiliser les opérateurs de champ.
- Lire les méthodes `get`, `first`, `exists`, `count`.
- Extraire des valeurs avec `values` et `values_list`.
- Calculer des agrégats.

---

## 1. Construire un QuerySet

```python
from membres.models import Membre

membres = Membre.objects.all()
actifs = membres.filter(actif=True)
recents = actifs.order_by("-date_inscription")
```

Les méthodes se chaînent et renvoient un nouveau QuerySet. Le SQL n'est pas
encore envoyé.

![Chaîne QuerySet Django](static/images/queryset.svg)

## 2. L'évaluation paresseuse

```python
membres = Membre.objects.filter(actif=True)   # aucun SQL
print(membres)                                # évaluation
for membre in membres:                        # évaluation
    print(membre)
```

Une fois évalué, le résultat est mis en cache pour la durée de vie de l'objet
QuerySet.

```python
membres = Membre.objects.all()
list(membres)   # premier SQL
list(membres)   # réutilise le cache
```

Attention : un QuerySet recréé ou filtré à nouveau repart de zéro.

## 3. Filtrer

```python
Membre.objects.filter(nom="Martin")
Membre.objects.filter(nom__icontains="mar")
Membre.objects.filter(role=Membre.Role.ADMINISTRATEUR)
Membre.objects.filter(actif=True, role=Membre.Role.EDITEUR)
```

Plusieurs arguments dans `filter()` sont combinés avec ET.

Pour un OU, utiliser `Q` :

```python
from django.db.models import Q

Membre.objects.filter(
    Q(prenom__icontains="alice") | Q(email__icontains="alice")
)
```

Pour un ET avec des conditions complexes :

```python
Membre.objects.filter(
    Q(actif=True) & (Q(role="editeur") | Q(role="administrateur"))
)
```

## 4. Les opérateurs de champ

Le double underscore sépare le champ de l'opération :

| Opérateur | Signification |
|-----------|---------------|
| `__exact` | égalité exacte (souvent implicite) |
| `__iexact` | égalité insensible à la casse |
| `__contains` | contient |
| `__icontains` | contient, insensible à la casse |
| `__startswith` | commence par |
| `__endswith` | finit par |
| `__gt`, `__gte` | supérieur, supérieur ou égal |
| `__lt`, `__lte` | inférieur, inférieur ou égal |
| `__in` | appartient à une liste |
| `__isnull` | vaut NULL |

```python
Membre.objects.filter(date_inscription__gte="2026-01-01")
Membre.objects.filter(role__in=["editeur", "administrateur"])
Membre.objects.filter(telephone__isnull=False)
```

Pour les dates, les transformations sont utiles :

```python
Membre.objects.filter(date_inscription__year=2026)
Membre.objects.filter(date_inscription__month=12)
```

## 5. Exclure

```python
Membre.objects.exclude(role=Membre.Role.UTILISATEUR)
Membre.objects.exclude(email__endswith="@example.com")
```

`exclude()` inverse la condition.

## 6. Trier

```python
Membre.objects.order_by("nom")
Membre.objects.order_by("-date_inscription")
Membre.objects.order_by("role", "nom", "prenom")
```

Le tri par défaut vient de `Meta.ordering`. `order_by()` le remplace.

## 7. Récupérer un objet

```python
membre = Membre.objects.get(pk=1)
membre = Membre.objects.get(email="alice.martin@example.com")
```

`get()` attend exactement un résultat :

- aucun résultat : `Membre.DoesNotExist` ;
- plusieurs résultats : `Membre.MultipleObjectsReturned`.

Pour éviter l'exception :

```python
membre = Membre.objects.filter(pk=99999).first()
if membre is None:
    print("Introuvable")
```

## 8. Vérifier et compter

```python
Membre.objects.filter(actif=True).exists()
Membre.objects.count()
Membre.objects.filter(role="editeur").count()
```

`exists()` est plus léger que `count()` quand on veut seulement savoir si une
ligne existe.

## 9. Extraire des valeurs

```python
Membre.objects.values("prenom", "nom")
```

**Résultat attendu**

```text
<QuerySet [{"prenom": "Alice", "nom": "Martin"}, ...]>
```

```python
Membre.objects.values_list("email", flat=True)
```

**Résultat attendu**

```text
<QuerySet ["alice.martin@example.com", ...]>
```

`values()` renvoie des dictionnaires ; `values_list()` renvoie des tuples, ou une
liste plate avec `flat=True`.

## 10. Agrégats

```python
from django.db.models import Count

Membre.objects.values("role").annotate(total=Count("id")).order_by("role")
```

**Résultat attendu**

```text
[
    {"role": "administrateur", "total": 1},
    {"role": "editeur", "total": 1},
    {"role": "utilisateur", "total": 2},
]
```

Autres agrégats : `Sum`, `Avg`, `Min`, `Max`.

```python
from django.db.models import Count

total = Membre.objects.aggregate(nombre=Count("id"))
print(total)
```

**Résultat attendu**

```text
{"nombre": 4}
```

## 11. Optimiser les relations

Avec des relations, éviter le problème N+1 :

```python
# Mauvais : une requête par membre
for membre in Membre.objects.all():
    print(membre.role)

# Avec une relation ForeignKey
articles = Article.objects.select_related("auteur")
```

- `select_related` pour les relations un-à-un et plusieurs-à-un ;
- `prefetch_related` pour les relations plusieurs-à-plusieurs et inverses.

Le modèle `Membre` n'a pas de relation, mais ces méthodes seront utiles dans un
projet plus grand.

## 12. Vérifier dans le shell

```bash
python manage.py shell
```

```python
from membres.models import Membre

from django.db.models import Count

print(Membre.objects.filter(actif=True).count())
print(Membre.objects.filter(nom__icontains="mar").values_list("email", flat=True))
print(Membre.objects.values("role").annotate(total=Count("id")))
```

## Vérifier dans le navigateur

1. Ouvrir `/?q=alice` : la recherche utilise `Q`.
2. Ouvrir `/?tri=recent` : le tri utilise `order_by`.
3. Créer plus de 8 membres : la pagination limite le QuerySet.
4. Ouvrir `/?tri=inconnu` : le tri revient à `nom` grâce à la liste blanche.

## Points clés

- Un QuerySet est paresseux et se met en cache après évaluation.
- `filter()` combine les conditions avec ET.
- `Q` permet le OU et les combinaisons complexes.
- Le double underscore exprime les opérations de champ.
- `get()` attend exactement un objet.
- `values()` et `values_list()` extraient des colonnes.
- `annotate()` et `aggregate()` calculent des totaux.

---

Précédent : [Personnaliser l'admin](15-personnaliser-admin.md) | Suivant : [Fichiers statiques et styles](17-fichiers-statiques.md)
