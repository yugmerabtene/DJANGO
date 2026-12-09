# Chapitre 01 — Introduction à Django

## Projet fil rouge — où en est-on ?

Aucun fichier n'est encore créé. Ce chapitre présente le framework et le projet
que nous allons construire.

À la fin du cours :

```text
DJANGO/
├── config/          ← configuration du projet
├── membres/         ← application de gestion des utilisateurs
├── templates/       ← pages HTML
├── static/          ← CSS et images
└── manage.py        ← commandes Django
```

---

## Objectifs

- Comprendre ce qu'est Django.
- Distinguer un projet et une application.
- Découvrir le modèle MTV.
- Comprendre le rôle de l'ORM et de l'administration.
- Situer Django par rapport à FastAPI.

---

## 1. Qu'est-ce que Django ?

Django est un framework web Python « batteries incluses ». Il fournit :

- un serveur de développement ;
- un routeur d'URL ;
- un moteur de templates ;
- une couche d'accès aux bases de données (ORM) ;
- une interface d'administration ;
- des formulaires et une validation ;
- des outils de sécurité et de déploiement.

Il est utilisé pour des sites éditoriaux, des applications métier, des
back-offices et des API.

Site officiel : <https://www.djangoproject.com/>.

## 2. Django ou FastAPI ?

| Besoin | Django | FastAPI |
|--------|--------|---------|
| Site HTML complet | Excellent | Possible, avec templates |
| API JSON pure | Possible, avec DRF | Excellent |
| Administration prête | Oui | Non |
| ORM intégré | Oui | Non, via SQLAlchemy |
| Documentation interactive | Non | Oui, Swagger |
| Courbe d'apprentissage | Moyenne | Faible à moyenne |

Ce cours ne remplace pas le cours FastAPI : il montre une autre façon de
construire une application web, avec plus de conventions et d'outils intégrés.

## 3. Projet et application

Un **projet** Django contient la configuration globale :

- réglages ;
- routage principal ;
- point d'entrée WSGI/ASGI.

Une **application** est un module réutilisable qui possède ses modèles, vues,
routes et templates. Un projet peut contenir plusieurs applications.

Dans ce cours :

- projet : `config` ;
- application : `membres`.

## 4. Le modèle MTV

Django organise le code selon le schéma **MTV** :

- **Model** : les données et les règles métier.
- **Template** : la présentation HTML.
- **View** : la logique qui reçoit la requête et prépare la réponse.

![Architecture MTV de Django](static/images/architecture-mtv.svg)

Le cycle est le suivant :

1. Le navigateur demande une URL.
2. Le routeur choisit une vue.
3. La vue interroge les modèles.
4. La vue transmet un contexte au template.
5. Le template produit le HTML.
6. Django renvoie la réponse HTTP.

## 5. L'ORM

L'ORM (*Object-Relational Mapping*) traduit les objets Python en requêtes SQL.

Au lieu d'écrire :

```sql
SELECT * FROM membres_membre WHERE actif = 1 ORDER BY nom;
```

on écrit :

```python
Membre.objects.filter(actif=True).order_by("nom")
```

Avantages :

- code lisible et portable ;
- protection contre l'injection SQL ;
- migrations versionnées ;
- validation des types.

Django supporte SQLite, PostgreSQL, MySQL, MariaDB et Oracle. Ce cours utilise
SQLite en local et MySQL avec Docker.

## 6. L'administration

Django génère une interface d'administration à partir des modèles. Elle permet
de consulter, créer, modifier et supprimer les données sans écrire de page.

Elle ne remplace pas l'interface publique : c'est un outil interne pour les
administrateurs.

## 7. Sécurité incluse

Django protège par défaut contre plusieurs attaques :

- injection SQL, via l'ORM ;
- XSS, via l'échappement des templates ;
- CSRF, via les jetons de formulaire ;
- clics détournés, via l'en-tête `X-Frame-Options` ;
- fuites de contenu, via les en-têtes de sécurité.

Il reste nécessaire de configurer correctement la production : clé secrète,
`DEBUG=False`, `ALLOWED_HOSTS`, HTTPS et sauvegardes.

## 8. Ce que nous allons construire

Une application de gestion de membres avec :

- liste, recherche, tri et pagination ;
- fiche détaillée ;
- ajout, modification et suppression ;
- validation des e-mails ;
- administration personnalisée ;
- page 404 ;
- CSS ;
- Docker et MySQL.

## Vérifier

Vous devez être capable de :

- expliquer la différence entre un projet et une application ;
- citer les trois parties du modèle MTV ;
- expliquer à quoi sert l'ORM ;
- dire pourquoi l'administration ne remplace pas l'interface publique.

Si une réponse reste floue, relisez la section correspondante avant de continuer.

---

## Points clés

- Django est un framework web Python complet.
- Un projet contient la configuration ; une application contient une partie
  fonctionnelle.
- MTV signifie Model, Template, View.
- L'ORM évite d'écrire du SQL à la main.
- L'admin est généré à partir des modèles.
- Django intègre de nombreuses protections de sécurité.

---

Précédent : [Guide VSCode et navigateur](00-guide-vscode-navigateur.md) | Suivant : [Environnement et installation](02-environnement-installation.md)
