# EMI Covoiturage : API (sprint 1)

API REST FastAPI du projet EMI Covoiturage (covoiturage entre élèves de l'EMI).

Fonctionnalités : comptes réservés à l'école (US-01), publication (US-02), recherche (US-03), détail (US-04),
réservation sans surréservation (US-05), annulation d'une réservation (US-06), annulation d'un trajet (US-07),
modification (US-08), liste des passagers (US-09), notifications (US-10), profil (US-11) et administration (US-12).

## Installation

```bash
cd backend
python -m venv venv
source venv/bin/activate        # Windows : venv\Scripts\activate
pip install -r requirements.txt
```

## Lancement en local

Sans configuration, l'API utilise une base SQLite (`covoiturage.db`), pratique pour tester.

```bash
uvicorn app.main:app --reload
```

La documentation interactive Swagger est disponible sur http://localhost:8000/docs.

### Avec PostgreSQL (base prévue par le cahier des charges)

```bash
docker compose up -d                       # lance PostgreSQL
cp .env.example .env                       # puis adapter les valeurs
export $(grep -v '^#' .env | xargs)        # Windows : définir les variables à la main
uvicorn app.main:app --reload
```

## Configuration (variables d'environnement)

| Variable | Rôle | Valeur par défaut |
|---|---|---|
| DATABASE_URL | Connexion à la base | sqlite:///./covoiturage.db |
| SECRET_KEY | Clé de signature des jetons JWT | à changer en production |
| ALLOWED_EMAIL_DOMAIN | Domaine e-mail de l'école (à confirmer) | emi.ac.ma |
| TOKEN_MINUTES | Durée de validité d'un jeton | 720 |
| CORS_ORIGINS | Adresses de l'interface autorisées | http://localhost:5173 |
| ADMIN_EMAILS | E-mails promus administrateur (séparés par des virgules) | aucun |

## Routes

| Méthode | Route | Rôle | User story |
|---|---|---|---|
| POST | /auth/inscription | Créer un compte (e-mail de l'école) | US-01 |
| POST | /auth/connexion | Se connecter, obtenir un jeton JWT | US-01 |
| POST | /auth/deconnexion | Se déconnecter | US-01 |
| GET | /auth/moi | Profil de l'utilisateur connecté | US-01 |
| POST | /trajets | Publier un trajet | US-02 |
| GET | /trajets?destination=&date= | Rechercher des trajets | US-03 |
| POST | /trajets/{id}/reservations | Réserver une place | US-05 |
| GET | /trajets/moi | Mes trajets de conducteur | US-07 |
| GET | /trajets/{id} | Détail d'un trajet | US-04 |
| PUT | /trajets/{id} | Modifier un trajet sans réservation | US-08 |
| DELETE | /trajets/{id} | Annuler un trajet publié | US-07 |
| GET | /trajets/{id}/passagers | Passagers d'un trajet (conducteur) | US-09 |
| GET | /reservations | Mes réservations | US-06 |
| DELETE | /reservations/{id} | Annuler une réservation | US-06 |
| GET | /notifications | Mes notifications | US-10 |
| GET | /notifications/non-lues | Nombre de notifications non lues | US-10 |
| POST | /notifications/lues | Tout marquer comme lu | US-10 |
| GET, PUT | /profil | Consulter et modifier son profil | US-11 |
| GET | /admin/trajets, /admin/utilisateurs | Listes d'administration | US-12 |
| DELETE | /admin/trajets/{id}, /admin/utilisateurs/{id} | Supprimer un trajet ou un compte | US-12 |

Les routes protégées demandent l'en-tête `Authorization: Bearer <jeton>`.

## Test de bout en bout

```bash
python tests/smoke_test.py
```

Le script vérifie les règles métier (55 vérifications), dont les 12 réservations simultanées sur une seule place.

## Déploiement (Render)

- Créer une base PostgreSQL et un service web Python sur Render.
- Commande de build : `pip install -r backend/requirements.txt`
- Commande de démarrage : `cd backend && uvicorn app.main:app --host 0.0.0.0 --port $PORT`
- Renseigner DATABASE_URL, SECRET_KEY, ALLOWED_EMAIL_DOMAIN, ADMIN_EMAILS et CORS_ORIGINS (adresse de l'interface).
