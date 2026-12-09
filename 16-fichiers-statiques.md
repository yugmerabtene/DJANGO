# Chapitre 16 — Fichiers statiques et styles

## Projet fil rouge — où en est-on ?

On habille l'application avec une feuille de style et des images SVG. À la fin de
ce chapitre :

```text
DJANGO/
├── config/settings.py          ← [MODIFIÉ]
├── static/
│   ├── css/
│   │   └── style.css           ← [NOUVEAU]
│   └── images/
│       ├── logo.svg            ← [NOUVEAU]
│       ├── architecture-mtv.svg
│       └── docker-architecture.svg
└── templates/base.html         ← [MODIFIÉ]
```

---

## Objectifs

- Configurer les fichiers statiques.
- Utiliser `{% static %}`.
- Créer une feuille de style responsive.
- Ajouter des images SVG.
- Distinguer fichiers statiques et fichiers média.
- Comprendre le rôle de `STATIC_ROOT`.

---

## 1. Configurer les fichiers statiques

**Fichier : `config/settings.py`** (modifié)

```python
STATIC_URL = "/static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"
```

- `STATIC_URL` : préfixe des URL servies par le navigateur ;
- `STATICFILES_DIRS` : dossiers source du projet ;
- `STATIC_ROOT` : dossier de destination de `collectstatic`.

Le slash initial dans `/static/` est important. Sans lui, un lien relatif peut
devenir `/membres/static/...` sur une page imbriquée.

## 2. Créer le dossier

```bash
mkdir -p static/css static/images
```

## 3. Créer le logo

**Fichier : `static/images/logo.svg`** (nouveau)

```xml
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" role="img" aria-label="Logo gestion des utilisateurs">
  <rect width="64" height="64" rx="16" fill="#2457d6"/>
  <circle cx="32" cy="24" r="10" fill="#ffffff"/>
  <path d="M14 52c2-10 9-15 18-15s16 5 18 15" fill="#ffffff"/>
  <circle cx="49" cy="15" r="7" fill="#8fd3ff"/>
</svg>
```

Un SVG est un texte : il est léger, net à toutes les tailles et facile à
versionner.

## 4. Créer la feuille de style

**Fichier : `static/css/style.css`** (nouveau, extrait)

```css
:root {
    --fond: #f4f7fb;
    --surface: #ffffff;
    --texte: #172033;
    --texte-doux: #5d6b82;
    --bordure: #dbe3ef;
    --primaire: #2457d6;
    --danger: #b42318;
    --rayon: 16px;
}

* {
    box-sizing: border-box;
}

body {
    margin: 0;
    background: var(--fond);
    color: var(--texte);
    font-family: system-ui, -apple-system, "Segoe UI", Roboto, Arial, sans-serif;
    line-height: 1.6;
}

.conteneur {
    width: min(1120px, calc(100% - 36px));
    margin: 0 auto;
    padding: 36px 0 64px;
}

.entete {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 24px;
    padding: 18px clamp(18px, 4vw, 56px);
    background: var(--surface);
    border-bottom: 1px solid var(--bordure);
}

.bouton {
    display: inline-flex;
    align-items: center;
    min-height: 42px;
    padding: 9px 16px;
    border: 1px solid var(--bordure);
    border-radius: 10px;
    background: var(--surface);
    color: var(--texte);
    font: inherit;
    font-weight: 700;
    text-decoration: none;
    cursor: pointer;
}

.bouton-principal {
    background: var(--primaire);
    border-color: var(--primaire);
    color: #ffffff;
}

.tableau-responsive {
    overflow-x: auto;
    background: var(--surface);
    border: 1px solid var(--bordure);
    border-radius: var(--rayon);
}

.tableau {
    width: 100%;
    border-collapse: collapse;
    min-width: 820px;
}

.tableau th,
.tableau td {
    padding: 14px 16px;
    border-bottom: 1px solid var(--bordure);
    text-align: left;
}

.badge-actif {
    background: #e8f7ef;
    color: #157347;
}

.badge-inactif {
    background: #f1f3f7;
    color: #5d6b82;
}

@media (max-width: 760px) {
    .entete {
        align-items: flex-start;
        flex-direction: column;
    }
}
```

La feuille complète du projet se trouve dans
[`static/css/style.css`](static/css/style.css). Elle ajoute les styles des
formulaires, des cartes, des messages, de la pagination et des fiches.

## 5. Lier la feuille de style

**Fichier : `templates/base.html`** (modifié)

```django
{% load static %}
<!doctype html>
<html lang="fr">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>{% block title %}Gestion des utilisateurs{% endblock %}</title>
    <link rel="icon" href="{% static 'images/logo.svg' %}" type="image/svg+xml">
    <link rel="stylesheet" href="{% static 'css/style.css' %}">
</head>
```

- `{% load static %}` charge la bibliothèque de balises ;
- `{% static '...' %}` construit l'URL finale ;
- `viewport` active le responsive ;
- le favicon réutilise le logo.

**Résultat attendu** : l'URL générée ressemble à `/static/css/style.css`.

## 6. Ajouter une image

```django
{% load static %}

<img src="{% static 'images/logo.svg' %}" alt="" width="42" height="42">
<img src="{% static 'images/architecture-mtv.svg' %}" alt="Architecture MTV de Django">
```

Règles d'accessibilité :

- `alt=""` pour une image purement décorative ;
- un texte utile pour une image porteuse d'information ;
- éviter de répéter dans `alt` le texte déjà présent à côté.

## 7. Vérifier les fichiers

```bash
python manage.py findstatic css/style.css images/logo.svg
```

**Résultat attendu**

```text
Found 'css/style.css' here:
  /.../DJANGO/static/css/style.css

Found 'images/logo.svg' here:
  /.../DJANGO/static/images/logo.svg
```

Si `findstatic` ne trouve rien, vérifier `STATICFILES_DIRS`.

## 8. Tester

```bash
python manage.py runserver
```

Ouvrir <http://127.0.0.1:8000/>.

**Résultat attendu** : la page utilise la police système, les cartes, les
boutons, le tableau et le logo. Réduire la fenêtre : la navigation et les fiches
s'adaptent.

Ouvrir directement <http://127.0.0.1:8000/static/css/style.css> : le fichier est
servi par le serveur de développement.

## 9. Statique et média

| Type | Exemple | Dossier |
|------|---------|---------|
| Statique | CSS, JS, logo | `static/` |
| Média | photo uploadée par un utilisateur | `media/` |

Les fichiers statiques font partie du code. Les médias sont des données
utilisateur : ils ne vont pas dans Git et nécessitent souvent un stockage
externe en production.

## 10. Erreurs courantes

| Symptôme | Cause |
|----------|-------|
| page sans CSS | `STATIC_URL` sans slash ou `{% load static %}` absent |
| `404` sur le CSS | fichier hors de `static/` ou `STATICFILES_DIRS` incorrect |
| CSS ancien | cache du navigateur ; recharger avec `Ctrl+F5` |
| `collectstatic` échoue | `STATIC_ROOT` absent ou conflit de dossier |

## Vérifier dans le navigateur

1. Recharger avec `Ctrl+F5`.
2. Ouvrir l'onglet **Réseau** des outils de développement.
3. Vérifier que `style.css` et `logo.svg` renvoient `200`.
4. Réduire la largeur sous 760 px.
5. Vérifier que le tableau devient défilable horizontalement.

## Points clés

- `STATIC_URL`, `STATICFILES_DIRS` et `STATIC_ROOT` ont des rôles différents.
- `{% static %}` construit les URL des fichiers statiques.
- Le serveur de développement sert les fichiers statiques automatiquement.
- Un SVG est léger et net.
- Le responsive se teste en réduisant la fenêtre.
- Les médias utilisateur sont séparés des fichiers statiques.

---

Précédent : [QuerySets](15-querysets.md) | Suivant : [WhiteNoise et collectstatic](17-whitenoise-collectstatic.md)
