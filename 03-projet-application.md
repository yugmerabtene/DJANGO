# Chapitre 03 — Projet et application

## Projet fil rouge — où en est-on ?

On crée le projet Django et l'application `membres`. À la fin de ce chapitre :

```text
DJANGO/
├── manage.py
├── db.sqlite3
├── config/
│   ├── __init__.py
│   ├── asgi.py
│   ├── settings.py      ← [MODIFIÉ]
│   ├── urls.py
│   └── wsgi.py
└── membres/             ← [NOUVEAU]
    ├── __init__.py
    ├── admin.py
    ├── apps.py
    ├── migrations/
    ├── models.py
    ├── tests.py
    └── views.py
```

---

## Objectifs

- Créer un projet avec `django-admin`.
- Créer une application avec `manage.py`.
- Comprendre le rôle des fichiers générés.
- Enregistrer l'application dans les réglages.
- Appliquer les migrations initiales.
- Lancer le serveur.

---

## 1. Créer le projet

Depuis le dossier `DJANGO/`, avec l'environnement virtuel activé :

```bash
django-admin startproject config .
```

Le point final est important :

- `django-admin startproject config .` crée les fichiers dans le dossier courant ;
- `django-admin startproject config` crée un sous-dossier `config/config/`.

Vérifier l'arborescence :

```text
config/
manage.py
```

## 2. Créer l'application

```bash
python manage.py startapp membres
```

Django génère le dossier `membres/` avec les fichiers de base.

## 3. Comprendre les fichiers

### `manage.py`

Point d'entrée des commandes :

```bash
python manage.py runserver
python manage.py migrate
python manage.py shell
```

Il configure `DJANGO_SETTINGS_MODULE` puis délègue à Django.

### `config/settings.py`

Contient la configuration : applications installées, base de données, templates,
langue, fichiers statiques, sécurité.

### `config/urls.py`

Routeur principal du projet. Il délègue aux applications.

### `config/wsgi.py` et `config/asgi.py`

Points d'entrée pour les serveurs de production. Gunicorn utilise `wsgi.py`.

### `membres/apps.py`

Configuration de l'application. Le fichier généré ressemble à :

```python
from django.apps import AppConfig


class MembresConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "membres"
```

## 4. Enregistrer l'application

**Fichier : `config/settings.py`** (modifié)

```python
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "membres",
]
```

Sans cette ligne, Django ignore les modèles, templates et migrations de
l'application.

## 5. Régler la langue et le fuseau horaire

**Fichier : `config/settings.py`** (modifié)

```python
LANGUAGE_CODE = "fr-fr"
TIME_ZONE = "Europe/Paris"
USE_I18N = True
USE_TZ = True
```

`USE_TZ=True` stocke les dates en UTC et les convertit à l'affichage. C'est le
réglage recommandé.

## 6. Vérifier la configuration

```bash
python manage.py check
```

**Résultat attendu**

```text
System check identified no issues (0 silenced).
```

## 7. Appliquer les migrations initiales

Django fournit des applications intégrées : `admin`, `auth`, `sessions`,
`contenttypes`. Leurs tables doivent être créées :

```bash
python manage.py migrate
```

**Résultat attendu**

```text
Operations to perform:
  Apply all migrations: admin, auth, contenttypes, sessions
Running migrations:
  Applying contenttypes.0001_initial... OK
  ...
```

Un fichier `db.sqlite3` apparaît à la racine. Il est ignoré par Git.

## 8. Lancer le serveur

```bash
python manage.py runserver
```

**Résultat attendu**

```text
Starting development server at http://127.0.0.1:8000/
Quit the server with CONTROL-C.
```

Ouvrir <http://127.0.0.1:8000/> : la page de bienvenue Django s'affiche.

## 9. Routes disponibles

À ce stade :

| URL | Résultat |
|-----|----------|
| `/` | page de bienvenue Django |
| `/admin/` | page de connexion de l'admin |

La route `/` sera remplacée au chapitre suivant.

## Vérifier dans le navigateur

1. Ouvrir <http://127.0.0.1:8000/>.
2. Vérifier le message de réussite de Django.
3. Ouvrir <http://127.0.0.1:8000/admin/>.
4. Vérifier la page de connexion.

## Points clés

- `startproject` crée la configuration ; `startapp` crée une application.
- `manage.py` lance les commandes du projet.
- Une application doit être ajoutée à `INSTALLED_APPS`.
- `python manage.py check` détecte les erreurs de configuration.
- `migrate` crée les tables des applications intégrées.
- `runserver` lance le serveur de développement sur le port 8000.

---

Précédent : [Environnement et installation](02-environnement-installation.md) | Suivant : [Vues et URLs](04-vues-et-urls.md)
