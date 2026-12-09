# Chapitre 18 — WhiteNoise et collectstatic

## Projet fil rouge — où en est-on ?

On prépare les fichiers statiques pour un déploiement sans serveur web séparé.
À la fin de ce chapitre :

```text
DJANGO/
├── requirements.txt        ← [MODIFIÉ]
├── config/settings.py      ← [MODIFIÉ]
└── staticfiles/            ← [NOUVEAU] dossier généré
```

---

## Objectifs

- Comprendre le problème des fichiers statiques en production.
- Installer WhiteNoise.
- Configurer `STATIC_ROOT` et `STORAGES`.
- Lancer `collectstatic`.
- Servir les fichiers avec `DEBUG=False`.
- Diagnostiquer les erreurs de manifest.

---

## 1. Le problème

En développement, `runserver` sert automatiquement `static/`.

En production, Gunicorn ne sert pas les fichiers statiques. Sans solution, le
navigateur reçoit une 404 pour le CSS et les images.

Deux approches :

1. un serveur web (Nginx) sert `/static/` ;
2. WhiteNoise sert les fichiers depuis l'application Django.

Ce cours utilise WhiteNoise : le déploiement reste simple, avec un seul
conteneur web.

## 2. Installer WhiteNoise

```bash
python -m pip install "whitenoise==6.12.0"
```

**Fichier : `requirements.txt`** (modifié)

```text
Django==5.2.20
whitenoise==6.12.0
```

## 3. Ajouter le middleware

**Fichier : `config/settings.py`** (modifié)

```python
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]
```

WhiteNoise doit être placé **juste après** `SecurityMiddleware` et avant les
middlewares qui pourraient renvoyer une réponse.

## 4. Configurer le stockage

**Fichier : `config/settings.py`** (modifié)

```python
DEBUG = os.getenv("DJANGO_DEBUG", "1") == "1"

STATIC_URL = "/static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"

STORAGES = {
    "default": {
        "BACKEND": "django.core.files.storage.FileSystemStorage",
    },
    "staticfiles": {
        "BACKEND": (
            "django.contrib.staticfiles.storage.StaticFilesStorage"
            if DEBUG
            else "whitenoise.storage.CompressedManifestStaticFilesStorage"
        ),
    },
}
```

- en développement, Django sert les fichiers source ;
- en production, WhiteNoise sert les fichiers collectés et compressés ;
- le manifest contient l'empreinte des fichiers pour le cache.

## 5. Collecter les fichiers

```bash
python manage.py collectstatic --noinput
```

**Résultat attendu**

```text
134 static files copied to '/.../DJANGO/staticfiles'.
```

Le nombre dépend des dependencies installées, notamment l'admin.

Le dossier `staticfiles/` est généré : il ne doit pas être versionné.

**Fichier : `.gitignore`** (extrait)

```text
staticfiles/
```

## 6. Servir en production locale

```bash
DJANGO_DEBUG=0 python manage.py runserver
```

Sous Windows PowerShell :

```powershell
$env:DJANGO_DEBUG="0"; python manage.py runserver
```

Ouvrir <http://127.0.0.1:8000/>.

**Résultat attendu** : la page et le CSS fonctionnent, servis par WhiteNoise.

Vérifier l'URL du CSS : elle contient une empreinte, par exemple :

```text
/static/css/style.4f3c2a1b7d9e.css
```

Cette empreinte permet un cache long : si le fichier change, l'URL change.

## 7. Vérifier les en-têtes

Dans les outils de développement, onglet **Réseau**, sélectionner le CSS :

- `Cache-Control: max-age=31536000, public` ;
- `Content-Encoding: br` ou `gzip` selon le navigateur ;
- `Content-Type: text/css`.

WhiteNoise compresse les fichiers et ajoute les en-têtes de cache.

## 8. Les erreurs de manifest

```text
ValueError: Missing staticfiles manifest entry for 'css/style.css'
```

Cause : `collectstatic` n'a pas été exécuté dans le même environnement que
celui qui sert l'application.

Solutions :

```bash
python manage.py collectstatic --noinput
```

ou, en développement uniquement :

```bash
DJANGO_DEBUG=1 python manage.py runserver
```

Ne pas désactiver le manifest en production : cela masque le problème.

## 9. Renommer un fichier

Si un fichier statique est renommé :

1. mettre à jour `{% static %}` ;
2. relancer `collectstatic` ;
3. vider le cache du navigateur.

Le manifest est régénéré.

## 10. Ordre des opérations en production

```bash
python manage.py migrate --noinput
python manage.py collectstatic --noinput
gunicorn config.wsgi:application --bind 0.0.0.0:8000
```

`collectstatic` doit tourner après l'installation des dependencies et avant le
démarrage de Gunicorn.

## Vérifier dans le navigateur

1. Lancer `collectstatic`.
2. Lancer le serveur avec `DJANGO_DEBUG=0`.
3. Ouvrir la page d'accueil.
4. Vérifier le CSS, le logo et les images.
5. Ouvrir une fiche : le style doit rester correct.
6. Vérifier que l'URL du CSS contient une empreinte.

## Points clés

- Gunicorn ne sert pas les fichiers statiques.
- WhiteNoise sert les fichiers depuis Django.
- Le middleware se place après `SecurityMiddleware`.
- `collectstatic` copie les fichiers vers `STATIC_ROOT`.
- En production, le stockage utilise un manifest avec empreinte.
- Une erreur de manifest signifie souvent que `collectstatic` n'a pas tourné.

---

Précédent : [Fichiers statiques et styles](17-fichiers-statiques.md) | Suivant : [Dockeriser Django et MySQL](19-docker-mysql.md)
