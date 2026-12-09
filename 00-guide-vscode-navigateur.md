# Guide — VSCode et navigateur

Ce guide accompagne tout le cours Django. Il montre comment préparer
l'environnement, lancer le serveur de développement et vérifier chaque écran
directement dans le **navigateur**.

## Objectifs

- Installer Python et VSCode.
- Créer un environnement virtuel et installer Django.
- Lancer le serveur de développement.
- Vérifier les pages, les formulaires et l'administration dans le navigateur.
- Diagnostiquer les erreurs courantes.

## 1. Installer Python

Django 5.2 fonctionne avec Python 3.10 et plus. Le cours est vérifié avec Python
3.12.

- Télécharger Python depuis <https://www.python.org/downloads/>.
- Sous Windows, cocher **Add Python to PATH** pendant l'installation.

Vérifier dans un terminal :

```bash
python3 --version
```

Sous Windows :

```bat
python --version
```

## 2. Installer VSCode

- Télécharger VSCode depuis <https://code.visualstudio.com/>.
- Installer l'extension **Python** de Microsoft.
- Facultatif : l'extension **Django** pour la coloration des templates.

## 3. Ouvrir le dossier du projet

1. `Fichier > Ouvrir le dossier`.
2. Choisir le dossier `DJANGO/`.
3. Ouvrir le terminal intégré avec `Ctrl+`` ` (Ctrl + accent grave).

Le terminal s'ouvre dans le dossier du projet.

## 4. Créer un environnement virtuel

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Sous Windows PowerShell :

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```

Sous Windows `cmd` :

```bat
py -m venv .venv
.venv\Scripts\activate.bat
```

Vérifier l'interpréteur :

```bash
python -c "import sys; print(sys.executable)"
```

Le chemin doit pointer vers `.venv`.

Dans VSCode, sélectionner l'interpréteur :

1. `Ctrl+Shift+P`.
2. `Python: Select Interpreter`.
3. Choisir celui de `.venv`.

## 5. Installer Django

```bash
python -m pip install "Django==5.2.20"
```

Vérifier :

```bash
python -m django --version
```

Résultat attendu :

```text
5.2.20
```

## 6. Créer un projet de test

```bash
django-admin startproject config .
```

Le point final est important : il crée les fichiers dans le dossier courant et
non dans un sous-dossier `config/`.

Démarrer le serveur :

```bash
python manage.py runserver
```

Sortie attendue :

```text
Starting development server at http://127.0.0.1:8000/
Quit the server with CONTROL-C.
```

Laisser le serveur tourner pendant les tests. `Ctrl+C` l'arrête.

## 7. Vérifier dans le navigateur

Ouvrir <http://127.0.0.1:8000/>.

Résultat attendu : la page de bienvenue Django, avec la fusée et le message
« The install worked successfully! Congratulations! ».

Cette page disparaît dès que vous ajoutez votre propre route `/`.

## 8. Utiliser le navigateur comme outil de vérification

Pour chaque chapitre, vérifier :

1. **L'URL** : la barre d'adresse indique le bon chemin.
2. **Le statut** : dans les outils de développement (`F12`), onglet
   **Réseau**, la requête doit renvoyer `200`, `302` ou `404` selon le cas.
3. **Le contenu** : le titre, les données et les messages sont visibles.
4. **Le formulaire** : les champs se remplissent, la validation affiche les
   erreurs, l'enregistrement redirige vers la bonne page.
5. **Le responsive** : réduire la largeur de la fenêtre pour vérifier que le
   tableau et le formulaire restent lisibles.

## 9. Vérifier les erreurs courantes

| Symptôme | Cause probable |
|----------|----------------|
| `TemplateDoesNotExist` | mauvais chemin dans `render()` ou dossier absent |
| `NoReverseMatch` | nom de route erroné ou arguments manquants |
| `OperationalError: no such table` | migrations non appliquées |
| `DisallowedHost` | hôte absent de `ALLOWED_HOSTS` |
| Page sans CSS | `STATIC_URL` ou `collectstatic` mal configuré |
| `CSRF verification failed` | formulaire POST sans `{% csrf_token %}` |

## 10. Commandes utiles

```bash
python manage.py runserver      # serveur de développement
python manage.py check          # vérifie la configuration
python manage.py makemigrations # prépare les migrations
python manage.py migrate        # applique les migrations
python manage.py shell          # console interactive
python manage.py test           # lance les tests
python manage.py collectstatic  # copie les fichiers statiques
```

## 11. Tests de la fin de chapitre

Chaque chapitre se termine par une vérification simple :

- la page s'ouvre dans le navigateur ;
- l'action demandée produit le résultat attendu ;
- la console du serveur ne signale pas d'erreur.

Si une page renvoie une erreur, lire la trace complète dans le terminal : Django
indique le fichier, la ligne et le type d'erreur.

## Points clés

- Un environnement virtuel isole les dependencies du projet.
- `python manage.py runserver` lance le serveur de développement.
- `runserver` recharge automatiquement le code.
- Le navigateur et les outils de développement suffisent pour vérifier le cours.
- Toujours lire la console Django en cas d'erreur.

---

Suivant : [Introduction](01-introduction.md)
