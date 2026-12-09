# Chapitre 19 — Dockeriser Django et MySQL

## Projet fil rouge — où en est-on ?

On exécute l'application dans deux conteneurs : Django et MySQL. À la fin de ce
chapitre :

```text
DJANGO/
├── requirements.txt      ← [MODIFIÉ]
├── config/settings.py    ← [MODIFIÉ]
├── Dockerfile            ← [NOUVEAU]
├── docker-compose.yml    ← [NOUVEAU]
├── docker/mysql/init/01-grant-test-database.sh ← [NOUVEAU]
├── .env.example          ← [NOUVEAU]
└── .dockerignore         ← [NOUVEAU]
```

---

## Objectifs

- Configurer Django pour MySQL.
- Écrire un Dockerfile.
- Écrire un fichier Compose avec deux services.
- Attendre que MySQL soit prêt.
- Appliquer les migrations au démarrage.
- Collecter les fichiers statiques.
- Diagnostiquer les erreurs de connexion.

---

## 1. Configurer la base MySQL

**Fichier : `config/settings.py`** (modifié)

```python
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

if os.getenv("DB_ENGINE", "sqlite").lower() in {"mysql", "mariadb"}:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.mysql",
            "NAME": os.getenv("MYSQL_DATABASE", "gestion_utilisateurs"),
            "USER": os.getenv("MYSQL_USER", "django"),
            "PASSWORD": os.getenv("MYSQL_PASSWORD", "django"),
            "HOST": os.getenv("DB_HOST", "127.0.0.1"),
            "PORT": os.getenv("DB_PORT", "3306"),
            "CONN_MAX_AGE": 60,
            "OPTIONS": {"charset": "utf8mb4"},
        }
    }
else:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / "db.sqlite3",
        }
    }
```

Sans `DB_ENGINE=mysql`, le projet utilise SQLite. C'est pratique pour les tests
locaux et pour suivre les premiers chapitres sans Docker.

### Lire les variables de production

**Fichier : `config/settings.py`** (extrait)

```python
SECRET_KEY = os.getenv(
    "DJANGO_SECRET_KEY",
    "dev-seulement-changez-cette-cle-en-production",
)

DEBUG = os.getenv("DJANGO_DEBUG", "1") == "1"

ALLOWED_HOSTS = [
    hote.strip()
    for hote in os.getenv(
        "DJANGO_ALLOWED_HOSTS",
        "127.0.0.1,localhost,testserver,web",
    ).split(",")
    if hote.strip()
]

CSRF_TRUSTED_ORIGINS = [
    origine.strip()
    for origine in os.getenv("DJANGO_CSRF_TRUSTED_ORIGINS", "").split(",")
    if origine.strip()
]
```

En production, `DJANGO_DEBUG` vaut `0`, la clé secrète est unique et
`DJANGO_ALLOWED_HOSTS` contient le domaine réel. `CSRF_TRUSTED_ORIGINS` doit
correspondre à l'URL HTTPS utilisée par le navigateur.

## 2. Ajouter le pilote MySQL

**Fichier : `requirements.txt`** (modifié)

```text
Django==5.2.20
gunicorn==27.0.1
mysqlclient==2.3.2
whitenoise==6.12.0
```

`mysqlclient` est un pilote Python pour MySQL. Il nécessite les en-têtes MySQL
pour être compilé.

## 3. Le Dockerfile

**Fichier : `Dockerfile`** (nouveau)

```dockerfile
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        build-essential \
        default-libmysqlclient-dev \
        pkg-config \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

RUN python manage.py check

EXPOSE 8000

CMD ["gunicorn", "config.wsgi:application", "--bind", "0.0.0.0:8000", "--workers", "3"]
```

- `python:3.12-slim` : image légère ;
- `PYTHONUNBUFFERED=1` : logs immédiats ;
- les paquets système servent à compiler `mysqlclient` ;
- les dependencies sont copiées avant le code pour profiter du cache Docker ;
- `check` vérifie la configuration pendant le build ;
- Gunicorn sert l'application.

## 4. Le fichier .dockerignore

**Fichier : `.dockerignore`** (nouveau)

```text
.git
.gitignore
.env
.venv
venv
__pycache__
*.py[cod]
*.sqlite3
staticfiles
media
.pytest_cache
.DS_Store
```

Le fichier `.env` ne doit jamais entrer dans l'image : il contient des secrets.

## 5. Le fichier Compose

**Fichier : `docker-compose.yml`** (nouveau)

```yaml
services:
  db:
    image: mysql:8.4
    restart: unless-stopped
    environment:
      MYSQL_DATABASE: ${MYSQL_DATABASE:-gestion_membres}
      MYSQL_USER: ${MYSQL_USER:-gestion}
      MYSQL_PASSWORD: ${MYSQL_PASSWORD:-gestion}
      MYSQL_ROOT_PASSWORD: ${MYSQL_ROOT_PASSWORD:-root}
    volumes:
      - mysql_data:/var/lib/mysql
      - ./docker/mysql/init:/docker-entrypoint-initdb.d:ro
    healthcheck:
      test: ["CMD-SHELL", "mysqladmin ping -h 127.0.0.1 -uroot -p\"$${MYSQL_ROOT_PASSWORD}\" --silent"]
      interval: 5s
      timeout: 5s
      retries: 20
      start_period: 30s

  web:
    build: .
    restart: unless-stopped
    command: >
      sh -c "python manage.py migrate --noinput &&
             python manage.py collectstatic --noinput &&
             gunicorn config.wsgi:application --bind 0.0.0.0:8000 --workers 3"
    volumes:
      - .:/app
    ports:
      - "8000:8000"
    env_file:
      - .env
    environment:
      DB_ENGINE: mysql
      DB_HOST: db
      DB_PORT: 3306
    depends_on:
      db:
        condition: service_healthy

volumes:
  mysql_data:
```

Points importants :

- deux services : `web` et `db` ;
- `db` utilise MySQL 8.4 ;
- `mysql_data` conserve les données entre les redémarrages ;
- le healthcheck vérifie que MySQL répond ;
- `depends_on` attend l'état `healthy` ;
- `DB_HOST=db` utilise le nom du service Compose ;
- le port 3306 n'est pas exposé à l'hôte : seul `web` joint `db` ;
- le port 8000 est exposé pour le navigateur ;
- `collectstatic` tourne au démarrage avec les réglages de production.

Le dossier `docker/mysql/init` contient un script exécuté à la première création
du volume MySQL. Il autorise l'utilisateur applicatif à créer la base de test
utilisée par `manage.py test`.

**Fichier : `docker/mysql/init/01-grant-test-database.sh`** (nouveau)

```sh
#!/bin/sh

base="${MYSQL_DATABASE:-gestion_membres}"
utilisateur="${MYSQL_USER:-gestion}"

mysql --protocol=socket -uroot -p"${MYSQL_ROOT_PASSWORD}" <<SQL
GRANT ALL PRIVILEGES ON \`test_${base}\`.* TO '${utilisateur}'@'%';
FLUSH PRIVILEGES;
SQL
```

Ce script ne s'exécute que sur un volume MySQL vide. Pour un volume déjà créé,
exécuter la même autorisation manuellement ou repartir avec `docker compose down
-v`.

## 6. Le fichier .env.example

**Fichier : `.env.example`** (nouveau)

```text
DJANGO_SECRET_KEY=remplacez-cette-valeur-par-une-cle-longue-et-aleatoire
DJANGO_DEBUG=0
DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1
DJANGO_CSRF_TRUSTED_ORIGINS=http://localhost:8000

DB_ENGINE=mysql
MYSQL_DATABASE=gestion_membres
MYSQL_USER=gestion
MYSQL_PASSWORD=changez-ce-mot-de-passe
MYSQL_ROOT_PASSWORD=changez-ce-mot-de-passe-root
DB_HOST=db
DB_PORT=3306
```

Créer le fichier réel :

```bash
cp .env.example .env
```

Puis changer les secrets. Le fichier `.env` est ignoré par Git.

## 7. Construire et démarrer

```bash
docker compose up --build
```

**Résultat attendu**

```text
db-1   | ... ready for connections
web-1  | Applying migrations...
web-1  | 134 static files copied...
web-1  | [INFO] Starting gunicorn ...
web-1  | Listening at: http://0.0.0.0:8000
```

Ouvrir <http://127.0.0.1:8000/>.

## 8. Créer les données et l'admin

Dans un autre terminal :

```bash
docker compose exec web python manage.py creer_donnees
docker compose exec web python manage.py createsuperuser
```

Ouvrir ensuite `/admin/` et se connecter.

## 9. Vérifier MySQL

```bash
docker compose exec db mysql -u root -p
```

Saisir le mot de passe root, puis :

```sql
SHOW DATABASES;
USE gestion_membres;
SHOW TABLES;
SELECT id, prenom, nom, email FROM membres_membre;
```

**Résultat attendu** : la base `gestion_membres` et la table
`membres_membre` contiennent les membres.

## 10. Commandes utiles

```bash
docker compose ps                 # état des services
docker compose logs -f web        # logs Django
docker compose logs -f db         # logs MySQL
docker compose exec web sh        # shell dans le conteneur
docker compose down               # arrêter
docker compose down -v            # arrêter et supprimer les données
docker compose config             # vérifier la configuration Compose
```

## 11. Erreurs courantes

| Erreur | Cause |
|--------|-------|
| `Can't connect to MySQL server` | `db` pas encore prêt ou mauvais `DB_HOST` |
| `Access denied for user` | mot de passe ou utilisateur incorrect |
| `Unknown database` | `MYSQL_DATABASE` différent de `NAME` |
| `Missing staticfiles manifest entry` | `collectstatic` non exécuté |
| port 8000 déjà utilisé | arrêter l'autre serveur |
| données perdues après `down -v` | volume supprimé volontairement |

Lire les logs :

```bash
docker compose logs db
docker compose logs web
```

## 12. Production

Le montage `.:/app` sert au développement : il permet de modifier le code sans
reconstruire l'image. En production, supprimer ce montage et reconstruire
l'image :

```yaml
web:
  build: .
  # pas de volumes: .:/app
```

Configurer aussi :

- un vrai nom de domaine dans `DJANGO_ALLOWED_HOSTS` ;
- HTTPS et `DJANGO_CSRF_TRUSTED_ORIGINS` ;
- des sauvegardes MySQL ;
- un utilisateur MySQL dédié, sans droits root ;
- une clé secrète longue et unique.

## Vérifier dans le navigateur

1. Ouvrir <http://127.0.0.1:8000/>.
2. Vérifier le CSS et les images.
3. Créer un membre.
4. Recharger la page : le membre est toujours là.
5. Redémarrer avec `docker compose restart`.
6. Vérifier que les données sont conservées.
7. Ouvrir `/admin/` et gérer les membres.

## Points clés

- `DB_ENGINE=mysql` active MySQL ; sinon SQLite.
- `mysqlclient` est le pilote Python.
- Compose crée un réseau interne : `DB_HOST=db`.
- Le healthcheck évite de démarrer Django trop tôt.
- Les migrations et `collectstatic` tournent au démarrage.
- Le volume `mysql_data` conserve les données.
- Ne jamais versionner `.env`.

---

Précédent : [WhiteNoise et collectstatic](18-whitenoise-collectstatic.md) | Suivant : [Projet final](20-projet-final.md)
