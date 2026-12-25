# EMI Covoiturage : interface (React, PWA)

Interface mobile d'abord de l'application, installable sur l'écran d'accueil (manifeste PWA et service worker).

## Lancement en local

L'API doit tourner sur http://localhost:8000 (voir `backend/README.md`).

```bash
cd frontend
npm install
npm run dev        # http://localhost:5173
```

## Configuration

`VITE_API_URL` : adresse de l'API (par défaut http://localhost:8000). Copier `.env.example` en `.env` pour la changer.

## Écrans

Connexion et inscription, recherche, détail d'un trajet, publication, modification, mes trajets, passagers,
mes réservations, notifications, profil et administration.

## Déploiement (Vercel)

- Importer le dépôt GitHub, avec **Root Directory** : `frontend`.
- Framework : Vite. Build : `npm run build`. Sortie : `dist`.
- Variable d'environnement : `VITE_API_URL` = adresse de l'API sur Render.
- Ajouter ensuite l'adresse Vercel dans `CORS_ORIGINS` côté API.
