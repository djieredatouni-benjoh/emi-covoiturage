from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Utilisateur
from ..schemas import ProfilIn, ProfilOut
from ..security import utilisateur_courant

router = APIRouter(prefix="/profil", tags=["Profil (US-11)"])


@router.get("", response_model=ProfilOut)
def lire(user: Utilisateur = Depends(utilisateur_courant)):
    return user


@router.put("", response_model=ProfilOut)
def modifier(data: ProfilIn, db: Session = Depends(get_db), user: Utilisateur = Depends(utilisateur_courant)):
    """Nom, ville d'origine et téléphone modifiables ; l'e-mail ne l'est pas."""
    user.nom, user.ville_origine, user.telephone = data.nom, data.ville_origine, data.telephone
    db.commit()
    db.refresh(user)
    return user
