from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select, update
from sqlalchemy.orm import Session, joinedload

from ..database import get_db
from ..models import Reservation, Trajet, Utilisateur
from ..schemas import ReservationOut
from ..security import utilisateur_courant
from ..services import libelle_trajet, notifier
from .trajets import vers_sortie

router = APIRouter(prefix="/reservations", tags=["Réservations (US-05, US-06)"])


@router.get("", response_model=list[ReservationOut])
def mes_reservations(db: Session = Depends(get_db), user: Utilisateur = Depends(utilisateur_courant)):
    req = (select(Reservation).options(joinedload(Reservation.trajet).joinedload(Trajet.conducteur))
           .where(Reservation.passager_id == user.id).order_by(Reservation.date_creation.desc()))
    return [ReservationOut(id=r.id, statut=r.statut, date_creation=r.date_creation, trajet=vers_sortie(r.trajet))
            for r in db.scalars(req).all()]


@router.delete("/{reservation_id}", response_model=ReservationOut)
def annuler(reservation_id: int, db: Session = Depends(get_db), user: Utilisateur = Depends(utilisateur_courant)):
    """Annule la réservation du passager et libère la place dans la même transaction (EF-12)."""
    r = db.scalar(select(Reservation).options(joinedload(Reservation.trajet).joinedload(Trajet.conducteur))
                  .where(Reservation.id == reservation_id))
    if r is None or r.passager_id != user.id:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Réservation introuvable")
    if r.statut != "confirmee":
        raise HTTPException(status.HTTP_409_CONFLICT, "Cette réservation est déjà annulée")
    r.statut = "annulee"
    db.execute(update(Trajet).where(Trajet.id == r.trajet_id).values(places_restantes=Trajet.places_restantes + 1))
    notifier(db, r.trajet.conducteur_id, "annulation", f"{user.nom} a annulé sa réservation sur {libelle_trajet(r.trajet)}.")
    db.commit()
    db.refresh(r)
    db.refresh(r.trajet)
    return ReservationOut(id=r.id, statut=r.statut, date_creation=r.date_creation, trajet=vers_sortie(r.trajet))
