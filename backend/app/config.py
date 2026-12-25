import os

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./covoiturage.db")
SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-a-changer")
# Domaine e-mail de l'école (à confirmer) : seules ces adresses peuvent créer un compte (EF-01, objectif O4)
ALLOWED_EMAIL_DOMAIN = os.getenv("ALLOWED_EMAIL_DOMAIN", "emi.ac.ma").lower()
TOKEN_MINUTES = int(os.getenv("TOKEN_MINUTES", "720"))
CORS_ORIGINS = [o.strip() for o in os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",") if o.strip()]

# Adresses e-mail promues administrateur (séparées par des virgules)
ADMIN_EMAILS = {e.strip().lower() for e in os.getenv("ADMIN_EMAILS", "").split(",") if e.strip()}
