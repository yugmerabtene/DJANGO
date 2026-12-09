# Chapitre 02 — Environnement et installation

## Projet fil rouge — où en est-on ?

On prépare le dossier de travail. À la fin de ce chapitre :

```text
DJANGO/
└── .venv/           ← [NOUVEAU] environnement virtuel
```

Le projet Django lui-même sera créé au chapitre suivant.

---

## Objectifs

- Créer un environnement virtuel.
- Installer Django.
- Vérifier la version.
- Comprendre `pip` et les dependencies.
- Préparer un fichier `requirements.txt`.

---

## 1. Créer le dossier du cours

```bash
mkdir DJANGO
cd DJANGO
```

Toutes les commandes de ce cours sont exécutées depuis ce dossier.

## 2. Créer un environnement virtuel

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

Une fois activé, l'invite du terminal commence souvent par `(.venv)`.

Vérifier :

```bash
python -c "import sys; print(sys.executable)"
```

**Résultat attendu**

```text
/home/vous/Documents/COURS/DJANGO/.venv/bin/python
```

Sous Windows, le chemin contient `\.venv\Scripts\python.exe`.

## 3. Mettre pip à jour

```bash
python -m pip install --upgrade pip
```

## 4. Installer Django

```bash
python -m pip install "Django==5.2.20"
```

Vérifier :

```bash
python -m django --version
```

**Résultat attendu**

```text
5.2.20
```

Pourquoi une version précise ? Pour que les captures, les chemins et les
comportements correspondent au cours. En production, on peut accepter les
correctifs d'une même branche avec `Django>=5.2,<5.3`.

## 5. Comprendre pip

`pip` installe les paquets Python dans l'environnement actif.

Commandes utiles :

```bash
python -m pip list                  # paquets installés
python -m pip show Django           # détails d'un paquet
python -m pip install -r requirements.txt
python -m pip freeze > requirements.txt
```

Ne pas lancer `pip install` hors de l'environnement virtuel : les paquets
seraient installés dans Python système.

## 6. Créer requirements.txt

**Fichier : `requirements.txt`** (nouveau)

```text
Django==5.2.20
```

À la fin du cours, ce fichier contiendra aussi WhiteNoise, MySQL et Gunicorn.

## 7. Quitter et réactiver

Pour quitter l'environnement :

```bash
deactivate
```

Pour le réactiver plus tard :

```bash
source .venv/bin/activate
```

Sous Windows :

```powershell
.venv\Scripts\Activate.ps1
```

## 8. Vérifier l'environnement dans VSCode

1. `Ctrl+Shift+P`.
2. `Python: Select Interpreter`.
3. Choisir l'interpréteur qui pointe vers `.venv`.

Le terminal intégré doit afficher le même Python que `python -c "import sys;
print(sys.executable)"`.

## Vérifier dans le navigateur

Il n'y a pas encore de serveur. Cette étape se vérifie dans le terminal :

```bash
python -m django --version
```

La commande doit afficher `5.2.20` sans erreur.

## Points clés

- Un environnement virtuel isole les dependencies.
- `source .venv/bin/activate` active l'environnement sous Linux/macOS.
- `python -m pip install "Django==5.2.20"` installe la version du cours.
- `requirements.txt` permet de reproduire l'installation.
- `deactivate` quitte l'environnement.

---

Précédent : [Introduction](01-introduction.md) | Suivant : [Projet et application](03-projet-application.md)
