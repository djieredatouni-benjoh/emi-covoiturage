from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func, select, update
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Notification, Utilisateur
from ..schemas import NotificationOut
from ..security import utilisateur_courant

router = APIRouter(prefix="/notifications", tags=["Notifications (US-10)"])


@router.get("", response_model=list[NotificationOut])
def lister(db: Session = Depends(get_db), user: Utilisateur = Depends(utilisateur_courant)):
    return db.scalars(select(Notification).where(Notification.destinataire_id == user.id)
                      .order_by(Notification.date_creation.desc(), Notification.id.desc()).limit(50)).all()


@router.get("/non-lues")
def non_lues(db: Session = Depends(get_db), user: Utilisateur = Depends(utilisateur_courant)):
    n = db.scalar(select(func.count()).select_from(Notification)
                  .where(Notification.destinataire_id == user.id, Notification.lue.is_(False)))
    return {"non_lues": n}


@router.post("/lues", status_code=status.HTTP_204_NO_CONTENT)
def tout_marquer_lu(db: Session = Depends(get_db), user: Utilisateur = Depends(utilisateur_courant)):
    db.execute(update(Notification).where(Notification.destinataire_id == user.id).values(lue=True))
    db.commit()


@router.patch("/{notification_id}/lue", response_model=NotificationOut)
def marquer_lue(notification_id: int, db: Session = Depends(get_db), user: Utilisateur = Depends(utilisateur_courant)):
    n = db.get(Notification, notification_id)
    if n is None or n.destinataire_id != user.id:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Notification introuvable")
    n.lue = True
    db.commit()
    return n
