# Chapitre 20 — Projet final

## Projet fil rouge — où en est-on ?

L'application est complète. Ce chapitre relit l'ensemble, vérifie les tests et
prépare la mise en production.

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

---

## Objectifs

- Relire l'architecture complète.
- Lancer les tests.
- Vérifier les points de sécurité.
- Faire le lien avec le sommaire W3Schools.
- Identifier les prochaines étapes.

---

## 1. Le parcours complet

### Consultation

1. `/` affiche la liste.
2. La recherche filtre avec `Q`.
3. Le tri utilise une liste blanche.
4. La pagination limite à 8 membres.
5. `/1/` affiche la fiche détaillée.

### Gestion

1. `/ajouter/` affiche le formulaire.
2. Le POST valide les données.
3. Un e-mail en double est refusé.
4. Après succès, redirection vers la fiche.
5. `/1/modifier/` remplit le formulaire avec l'instance.
6. `/1/supprimer/` demande confirmation.
7. La suppression n'a lieu qu'en POST.

### Comptes publics

1. `/inscription/` crée un compte Django et une fiche membre.
2. L'adresse e-mail sert d'identifiant de connexion.
3. `/connexion/` ouvre une session.
4. `/mon-compte/` affiche le compte et la fiche associée.
5. `/mon-compte/supprimer/` supprime le compte et la fiche membre.
6. La déconnexion se fait en `POST`.

### Administration

1. `/admin/` exige une connexion.
2. La liste affiche les colonnes configurées.
3. Les filtres et la recherche fonctionnent.
4. Les actions activent ou désactivent en masse.
5. Les dates automatiques sont en lecture seule.

### Production

1. `collectstatic` prépare les fichiers.
2. WhiteNoise les sert avec compression et cache.
3. Docker lance Django et MySQL.
4. Le healthcheck attend MySQL.
5. Les migrations s'appliquent au démarrage.

## 2. Lancer les vérifications

```bash
python manage.py check
python manage.py test
```

**Résultat attendu**

```text
System check identified no issues (0 silenced).
Found 33 test(s).
...
Ran 33 tests ...
OK
```

Les tests couvrent :

- le modèle et son ordre ;
- l'index, la recherche, le tri et la pagination ;
- le détail et la 404 ;
- l'ajout, le doublon d'e-mail, la modification et la suppression ;
- la vue de test et le template 404 ;
- l'inscription, la connexion et la déconnexion ;
- la suppression du compte et de la fiche membre ;
- l'admin et la commande de données.

## 3. Vérifier les migrations

```bash
python manage.py showmigrations membres
python manage.py makemigrations --check --dry-run
```

**Résultat attendu**

```text
membres
 [X] 0001_initial
 [X] 0002_telephone_role_actif_dates
 [X] 0003_membre_utilisateur

No changes detected
```

`makemigrations --check` échoue si un changement de modèle n'a pas de migration.
C'est utile en intégration continue.

## 4. Vérifier la production localement

```bash
python manage.py collectstatic --noinput
DJANGO_DEBUG=0 python manage.py runserver
```

Sous Windows PowerShell :

```powershell
$env:DJANGO_DEBUG="0"
python manage.py runserver
```

Vérifier :

- la page d'accueil ;
- le CSS avec empreinte ;
- une fiche ;
- le formulaire ;
- l'admin ;
- une URL inconnue : page 404 personnalisée.

## 5. Vérifier Docker

```bash
docker compose config
docker compose up --build
```

Puis :

```bash
docker compose exec web python manage.py test
```

**Résultat attendu** : `Ran 33 tests ... OK`.

## 6. Checklist de sécurité

![Points de sécurité Django](static/images/securite.svg)

Avant un vrai déploiement :

- [ ] `DJANGO_DEBUG=0`.
- [ ] `DJANGO_SECRET_KEY` longue, aléatoire et secrète.
- [ ] `DJANGO_ALLOWED_HOSTS` limité au domaine réel.
- [ ] `DJANGO_CSRF_TRUSTED_ORIGINS` configuré en HTTPS.
- [ ] `.env` absent de Git.
- [ ] HTTPS activé devant Gunicorn.
- [ ] Sauvegardes MySQL planifiées.
- [ ] Utilisateur MySQL dédié, sans droits root.
- [ ] Comptes admin nominatifs.
- [ ] Mots de passe solides.
- [ ] Dependencies à jour.
- [ ] Journaux conservés et surveillés.

Les pages personnelles sont protégées par `login_required`. La gestion publique
des membres reste ouverte dans ce cours pour rester simple ; pour une vraie
application, ajouter des permissions ou réserver cette gestion à l'admin.

## 7. Correspondance avec W3Schools

| Sujet W3Schools | Chapitre |
|-----------------|----------|
| Introduction | 01 |
| Getting Started | 02, 03 |
| Create Project | 03 |
| Create App | 03 |
| Views | 04 |
| URLs | 04 |
| Templates | 05 |
| Template Variables | 05 |
| Template Tags | 06 |
| If Else | 06 |
| For Loop | 06 |
| Comments | 06 |
| Include | 06, 11 |
| QuerySet | 16 |
| Create Model | 07 |
| Insert Data | 08 |
| Update Data | 08 |
| Delete Data | 08 |
| Update Model | 09 |
| Add Link | 10, 11 |
| Add Master Template | 11 |
| Add Main Index Page | 12 |
| 404 Template | 12 |
| Add Test View | 12 |
| Admin | 13 |
| Create User | 13 |
| Users and authentication | 13, 14 |
| Model Admin | 15 |
| Add Members | 11, 13 |
| Update Members | 11, 13 |
| Delete Members | 11, 13 |
| Deploy | 18, 19 |
| Deploy WhiteNoise | 18 |
| Deploy Docker | 19 |

## 8. Ce que vous avez appris

- Créer un projet et une application Django.
- Router des URLs avec paramètres et espaces de noms.
- Construire des templates avec héritage, filtres et balises.
- Modéliser des données et gérer les migrations.
- Utiliser l'ORM pour créer, lire, modifier et supprimer.
- Construire des formulaires validés.
- Protéger les POST avec CSRF.
- Créer un compte, connecter un utilisateur et protéger son espace personnel.
- Paginer et rechercher des données.
- Personnaliser l'admin.
- Servir des fichiers statiques avec WhiteNoise.
- Dockeriser Django et MySQL.

## 9. Prochaines étapes

- **Permissions avancées** : groupes, `LoginRequiredMixin` sur les vues de gestion.
- **Vues basées sur les classes** : `ListView`, `DetailView`, `CreateView`,
  `UpdateView`, `DeleteView`.
- **Tests avancés** : tests de formulaires, de permissions, de performance.
- **API** : Django REST Framework ou FastAPI.
- **PostgreSQL** : remplacer MySQL en production.
- **Tâches asynchrones** : Celery pour les e-mails et les traitements longs.
- **Observabilité** : journaux structurés, métriques, Sentry.
- **Accessibilité** : navigation clavier, contrastes, labels explicites.

## Vérifier une dernière fois

1. `python manage.py check` : aucune erreur.
2. `python manage.py test` : 33 tests OK.
3. `python manage.py makemigrations --check --dry-run` : aucun changement.
4. Page d'accueil, recherche, tri, pagination.
5. Ajout, modification, suppression.
6. Inscription, connexion, espace personnel et suppression du compte.
7. Admin.
8. `collectstatic` et `DEBUG=False`.
9. `docker compose up --build` avec MySQL.

## Points clés

- Le projet couvre le cycle complet d'une application Django.
- Les tests protègent les comportements essentiels.
- Les migrations doivent rester cohérentes avec les modèles.
- La production exige `DEBUG=False`, des secrets et HTTPS.
- Docker isole l'application et la base.
- La sécurité d'une application de gestion passe aussi par l'authentification
  des vues sensibles.

---

Précédent : [Dockeriser Django et MySQL](19-docker-mysql.md)
