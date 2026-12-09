# Cours complet Django — gestion des utilisateurs

Cours structuré en chapitres sur **Django**, le framework web Python qui fournit
les vues, le routing, les templates, l'ORM, l'administration et les outils de
déploiement. La documentation officielle est disponible sur
<https://docs.djangoproject.com/fr/stable/> et le sommaire de référence sur
<https://www.w3schools.com/django/>.

Chaque chapitre est autonome, contient des explications, des exemples de code
exécutables et des points clés à retenir.

Ce cours fait partie d'un parcours en trois temps. Il suppose les bases du
[cours Python](https://github.com/yugmerabtene/python) et peut être suivi après
le [cours FastAPI](https://github.com/yugmerabtene/fastApi). Les trois cours
gardent des projets séparés : le distributeur reste dans le cours Python, l'API
de tâches reste dans le cours FastAPI, et l'application de gestion des
utilisateurs reste ici.

Les vérifications se font directement dans le **navigateur** et dans
l'**administration Django**, pas dans Swagger.

![Architecture MTV de Django](static/images/architecture-mtv.svg)

---

## Convention terminologique

Les termes techniques sont conservés en anglais, avec une phrase française
autour : `lazy evaluation`, `routing`, `hashing`, `serialization`, `QuerySet`.
Cette convention évite les calques comme « évaluation paresseuse » et aligne le
vocabulaire sur la documentation Django.

## Ce que vous construisez

Une application web de gestion de membres :

- liste avec recherche, tri et pagination ;
- fiche détaillée ;
- ajout, modification et suppression avec confirmation ;
- validation des e-mails et refus des doublons ;
- inscription, connexion et espace personnel ;
- suppression de son propre compte et de sa fiche membre ;
- administration personnalisée avec actions ;
- page 404 personnalisée ;
- base SQLite en local, MySQL avec Docker ;
- interface habillée en CSS, sans dependency front-end.

Le projet final est le dossier courant. Il est déjà complet et testé ; les
chapitres expliquent comment le reconstruire pas à pas.

![Les deux conteneurs Docker](static/images/docker-architecture.svg)

---

## Prérequis

- Python 3.11+ (3.12 recommandé)
- Connaissances de base en Python (fonctions, classes, modules)
- Notions de HTML et de HTTP
- Docker et Docker Compose pour la partie déploiement

## Installation locale

```bash
python3 -m venv .venv
source .venv/bin/activate        # Linux / macOS
# .venv\Scripts\activate         # Windows

pip install -r requirements.txt
```

Sous Linux, `mysqlclient` a besoin des en-têtes MySQL :

```bash
sudo apt install build-essential default-libmysqlclient-dev pkg-config
```

Le projet utilise SQLite par défaut, même si `mysqlclient` est installé. Créez la
base locale et les données de démonstration :

```bash
python manage.py migrate
python manage.py creer_donnees
python manage.py runserver
```

Ouvrir ensuite :

- application : <http://127.0.0.1:8000/> ;
- administration : <http://127.0.0.1:8000/admin/>.

Pour créer un compte administrateur :

```bash
python manage.py createsuperuser
```

## Lancer avec Docker et MySQL

```bash
cp .env.example .env
```

Modifiez au minimum `DJANGO_SECRET_KEY`, `MYSQL_PASSWORD` et
`MYSQL_ROOT_PASSWORD` dans `.env`, puis :

```bash
docker compose up --build
```

Le service `web` applique les migrations, collecte les fichiers statiques et
démarre Gunicorn. Le service `db` lance MySQL 8.4 avec un volume persistant.

Ajouter les données de démonstration :

```bash
docker compose exec web python manage.py creer_donnees
```

Créer un administrateur :

```bash
docker compose exec web python manage.py createsuperuser
```

Arrêter les conteneurs :

```bash
docker compose down
```

Supprimer aussi les données MySQL :

```bash
docker compose down -v
```

---

## Plan du cours

### Démarrage

| # | Chapitre | Contenu |
|---|----------|---------|
| 00 | [Guide VSCode et navigateur](00-guide-vscode-navigateur.md) | Installation, environnement virtuel, lancement, vérification dans le navigateur |

### Partie 1 — Fondamentaux

| # | Chapitre | Contenu |
|---|----------|---------|
| 01 | [Introduction](01-introduction.md) | Qu'est-ce que Django, MTV, ORM, admin, écosystème |
| 02 | [Environnement et installation](02-environnement-installation.md) | Python, venv, pip, création du projet |
| 03 | [Projet et application](03-projet-application.md) | `django-admin`, `manage.py`, réglages, application `membres` |
| 04 | [Vues et URLs](04-vues-et-urls.md) | Fonctions de vue, routing, paramètres, espaces de noms |
| 05 | [Templates et variables](05-templates-variables.md) | Dossiers de templates, contexte, variables, filtres |
| 06 | [Tags, conditions, boucles et include](06-tags-conditions-boucles.md) | `{% if %}`, `{% for %}`, `{% url %}`, `{% include %}`, commentaires |

### Partie 2 — Modèles et données

| # | Chapitre | Contenu |
|---|----------|---------|
| 07 | [Modèles](07-modeles.md) | `models.Model`, champs, `Meta`, migrations, ORM |
| 08 | [Insérer, modifier et supprimer](08-crud-orm.md) | `create`, `save`, `update`, `delete`, shell Django |
| 09 | [Modifier un modèle](09-modifier-modele.md) | Ajout de champs, nouvelles migrations, évolution sans perte |
| 10 | [Afficher les données](10-afficher-donnees.md) | Requêtes dans les vues, contexte, tableaux, recherche |
| 11 | [Détails, liens et template maître](11-details-liens-master.md) | Fiche, formulaire CRUD, CSRF, `get_object_or_404`, héritage de template |
| 12 | [Index, 404 et vue de test](12-index-404-test.md) | Page d'accueil, pagination, 404 personnalisée, vue de diagnostic |

### Partie 3 — Administration, comptes et QuerySets

| # | Chapitre | Contenu |
|---|----------|---------|
| 13 | [Admin et utilisateurs](13-admin-utilisateurs.md) | Compte admin, enregistrement du modèle, premiers écrans |
| 14 | [Inscription, connexion et compte](14-authentification.md) | Compte Django, inscription, connexion, espace personnel, suppression |
| 15 | [Personnaliser l'admin](15-personnaliser-admin.md) | `list_display`, filtres, actions, champs en lecture seule |
| 16 | [QuerySets](16-querysets.md) | Filtres, exclusions, tri, agrégation, lazy evaluation |

### Partie 4 — Interface et production

| # | Chapitre | Contenu |
|---|----------|---------|
| 17 | [Fichiers statiques et styles](17-fichiers-statiques.md) | `static/`, `{% static %}`, CSS responsive, images SVG |
| 18 | [WhiteNoise et collectstatic](18-whitenoise-collectstatic.md) | `collectstatic`, compression, cache, erreurs classiques |
| 19 | [Dockeriser Django et MySQL](19-docker-mysql.md) | Dockerfile, Compose, MySQL, Gunicorn, migrations au démarrage |
| 20 | [Projet final](20-projet-final.md) | Relecture complète, tests, sécurité, déploiement, pistes |

Le code final est le projet lui-même. Les tests se trouvent dans
[`membres/tests.py`](membres/tests.py).

---

## Comment suivre ce cours

1. Suis le [guide VSCode et navigateur](00-guide-vscode-navigateur.md) pour préparer l'environnement.
2. Lis les chapitres dans l'ordre : chaque chapitre s'appuie sur les précédents.
3. Crée le projet `DJANGO/`, puis **ajoute/modifie les fichiers indiqués** dans chaque chapitre.
4. Ouvre <http://127.0.0.1:8000/> après chaque modification pour vérifier le résultat.
5. Termine chaque chapitre par la section **Points clés**.

### Conventions de lecture

Chaque chapitre utilise les mêmes repères que les autres cours :

- **Projet fil rouge** (en tête de chapitre) : l'arborescence à jour, avec `[NOUVEAU]` / `[MODIFIÉ]` sur les fichiers du chapitre.
- **Fichier : `chemin/fichier.py`** (au-dessus de chaque code) : le fichier exact où coller le code.
- **Résultat attendu** (après les codes) : ce que vous devez observer dans le navigateur, le terminal ou l'admin.
- **Vérifier dans le navigateur** : les manipulations à faire sur les pages.

## Projet fil rouge

Au fil du cours, nous construisons une application de gestion de membres. Elle
démarre avec une vue simple, ajoute des templates, un modèle, le CRUD, une
recherche, une pagination, l'admin, puis une configuration Docker avec MySQL.

Structure finale :

```text
DJANGO/
├── config/
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
├── membres/
│   ├── admin.py
│   ├── forms.py
│   ├── models.py
│   ├── urls.py
│   ├── views.py
│   ├── tests.py
│   ├── migrations/
│   └── management/commands/creer_donnees.py
├── templates/
│   ├── base.html
│   ├── 404.html
│   ├── partials/_messages.html
│   └── membres/
│       ├── index.html
│       ├── details.html
│       ├── formulaire.html
│       ├── confirmer_suppression.html
│       ├── inscription.html
│       ├── connexion.html
│       ├── mon_compte.html
│       ├── supprimer_compte.html
│       └── test.html
├── static/
│   ├── css/style.css
│   └── images/
├── docker/
│   └── mysql/init/01-grant-test-database.sh
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── .env.example
└── manage.py
```

![Le modèle Membre](static/images/modele-membre.svg)

---

## Vérification du code

Le projet est livré avec **33 tests** couvrant le modèle, les vues CRUD, la
recherche, la pagination, le template 404, l'admin, l'inscription, la connexion,
la suppression de compte et la commande de données.

```bash
python manage.py check
python manage.py test
```

Résultat attendu :

```text
System check identified no issues (0 silenced).
Ran 33 tests ...
OK
```

Environnement validé :

| Paquet | Version |
|--------|---------|
| Python | 3.12.3 |
| Django | 5.2.20 |
| WhiteNoise | 6.12.0 |

> Les captures et schémas de ce cours sont des **SVG originaux** créés pour
> expliquer le projet. Ils ne reprennent pas les images du site W3Schools.

---

## Remarques

- Le cours ne dépend d'aucun service payant.
- SQLite suffit pour apprendre ; MySQL est utilisé dans Docker.
- Les commandes sont données pour Linux/macOS et Windows lorsque les deux diffèrent.
- Ne versionnez jamais le fichier `.env` : utilisez `.env.example` comme modèle.
