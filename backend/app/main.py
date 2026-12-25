from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from . import config
from .database import Base, engine
from .routers import admin, auth, notifications, profil, reservations, trajets


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(bind=engine)  # sprint 1 : création directe des tables (migrations Alembic à ajouter ensuite)
    yield


app = FastAPI(title="EMI Covoiturage", version="0.2.0",
              description="API de covoiturage entre élèves de l'École Mohammadia d'Ingénieurs", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=config.CORS_ORIGINS, allow_credentials=True,
                   allow_methods=["*"], allow_headers=["*"])
app.include_router(auth.router)
app.include_router(trajets.router)
app.include_router(reservations.router)
app.include_router(notifications.router)
app.include_router(profil.router)
app.include_router(admin.router)


@app.get("/", tags=["Santé"])
def sante():
    return {"service": "EMI Covoiturage", "statut": "ok"}
