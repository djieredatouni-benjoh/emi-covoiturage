from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import delete, select, update
from sqlalchemy.orm import Session, joinedload

from ..database import get_db
from ..models import Notification, Reservation, Trajet, Utilisateur
from ..schemas import AdminUtilisateurOut, TrajetOut
from ..security import administrateur
from ..services import libelle_trajet, notifier
from .trajets import vers_sortie

router = APIRouter(prefix="/admin", tags=["Administration (US-12)"])


@router.get("/trajets", response_model=list[TrajetOut])
def tous_les_trajets(db: Session = Depends(get_db), _: Utilisateur = Depends(administrateur)):
    req = select(Trajet).options(joinedload(Trajet.conducteur)).order_by(Trajet.date_heure.desc()).limit(200)
    return [vers_sortie(t) for t in db.scalars(req).all()]


@router.get("/utilisateurs", response_model=list[AdminUtilisateurOut])
def tous_les_comptes(db: Session = Depends(get_db), _: Utilisateur = Depends(administrateur)):
    return db.scalars(select(Utilisateur).order_by(Utilisateur.id)).all()


@router.delete("/trajets/{trajet_id}", status_code=status.HTTP_204_NO_CONTENT)
def supprimer_trajet(trajet_id: int, db: Session = Depends(get_db), _: Utilisateur = Depends(administrateur)):
    """Retire un trajet abusif : il disparaît de l'application, les personnes concernées sont notifiées."""
    t = db.scalar(select(Trajet).options(joinedload(Trajet.conducteur)).where(Trajet.id == trajet_id))
    if t is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Trajet introuvable")
    if t.statut != "annule":
        t.statut = "annule"
        for r in db.scalars(select(Reservation).where(Reservation.trajet_id == trajet_id, Reservation.statut == "confirmee")).all():
            r.statut = "annulee_conducteur"
            notifier(db, r.passager_id, "trajet_annule", f"Le trajet {libelle_trajet(t)} a été retiré par l'administration.")
        notifier(db, t.conducteur_id, "trajet_annule", f"Votre trajet {libelle_trajet(t)} a été retiré par l'administration.")
    db.commit()


@router.delete("/utilisateurs/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def supprimer_compte(user_id: int, db: Session = Depends(get_db), admin: Utilisateur = Depends(administrateur)):
    """Supprime un compte abusif, ses trajets et ses réservations (les passagers concernés sont notifiés)."""
    u = db.get(Utilisateur, user_id)
    if u is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Compte introuvable")
    if u.role == "administrateur":
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Un compte administrateur ne peut pas être supprimé")
    ses_trajets = db.scalars(select(Trajet).where(Trajet.conducteur_id == user_id)).all()
    ids = [t.id for t in ses_trajets]
    for t in ses_trajets:
        for r in db.scalars(select(Reservation).where(Reservation.trajet_id == t.id, Reservation.statut == "confirmee")).all():
            notifier(db, r.passager_id, "trajet_annule", f"Le trajet {libelle_trajet(t)} a été retiré par l'administration.")
    db.flush()
    if ids:
        db.execute(delete(Reservation).where(Reservation.trajet_id.in_(ids)))
    for r in db.scalars(select(Reservation).where(Reservation.passager_id == user_id, Reservation.statut == "confirmee")).all():
        db.execute(update(Trajet).where(Trajet.id == r.trajet_id).values(places_restantes=Trajet.places_restantes + 1))
    db.execute(delete(Reservation).where(Reservation.passager_id == user_id))
    if ids:
        db.execute(delete(Trajet).where(Trajet.id.in_(ids)))
    db.execute(delete(Notification).where(Notification.destinataire_id == user_id))
    db.delete(u)
    db.commit()
