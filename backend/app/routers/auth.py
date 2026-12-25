from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from .. import config
from ..database import get_db
from ..models import Utilisateur
from ..schemas import ConnexionIn, InscriptionIn, TokenOut, UtilisateurOut
from ..security import creer_jeton, hasher, utilisateur_courant, verifier

router = APIRouter(prefix="/auth", tags=["Authentification (US-01)"])


@router.post("/inscription", response_model=UtilisateurOut, status_code=status.HTTP_201_CREATED)
def inscription(data: InscriptionIn, db: Session = Depends(get_db)):
    email = data.email.lower()
    if email.rsplit("@", 1)[-1] != config.ALLOWED_EMAIL_DOMAIN:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY,
                            f"Utilisez votre adresse e-mail de l'école (@{config.ALLOWED_EMAIL_DOMAIN})")
    if db.scalar(select(Utilisateur).where(Utilisateur.email == email)):
        raise HTTPException(status.HTTP_409_CONFLICT, "Un compte existe déjà avec cette adresse e-mail")
    user = Utilisateur(nom=data.nom, email=email, mot_de_passe_hache=hasher(data.mot_de_passe),
                       ville_origine=data.ville_origine, telephone=data.telephone,
                       role="administrateur" if email in config.ADMIN_EMAILS else "eleve")
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status.HTTP_409_CONFLICT, "Un compte existe déjà avec cette adresse e-mail")
    return user


@router.post("/connexion", response_model=TokenOut)
def connexion(data: ConnexionIn, db: Session = Depends(get_db)):
    user = db.scalar(select(Utilisateur).where(Utilisateur.email == data.email.lower()))
    if user is None or not verifier(data.mot_de_passe, user.mot_de_passe_hache):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "E-mail ou mot de passe incorrect")
    if user.email in config.ADMIN_EMAILS and user.role != "administrateur":
        user.role = "administrateur"
        db.commit()
    return TokenOut(access_token=creer_jeton(user.id))


@router.post("/deconnexion", status_code=status.HTTP_204_NO_CONTENT)
def deconnexion(_: Utilisateur = Depends(utilisateur_courant)):
    # Le jeton JWT est sans état : la déconnexion consiste, côté interface, à l'oublier.
    return None


@router.get("/moi", response_model=UtilisateurOut)
def moi(user: Utilisateur = Depends(utilisateur_courant)):
    return user
