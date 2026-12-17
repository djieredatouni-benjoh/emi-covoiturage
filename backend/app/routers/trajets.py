from datetime import date, datetime, time, timedelta

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, joinedload

from ..database import get_db
from ..models import Reservation, Trajet, Utilisateur
from ..schemas import ReservationOut, TrajetIn, TrajetOut
from ..security import utilisateur_courant

router = APIRouter(prefix="/trajets", tags=["Trajets (US-02, US-03, US-05)"])


def vers_sortie(t: Trajet) -> TrajetOut:
    return TrajetOut(id=t.id, conducteur_id=t.conducteur_id, conducteur_nom=t.conducteur.nom,
                     ville_depart=t.ville_depart, destination=t.destination, date_heure=t.date_heure,
                     nb_places=t.nb_places, places_restantes=t.places_restantes,
                     prix=float(t.prix), statut=t.statut)


@router.post("", response_model=TrajetOut, status_code=status.HTTP_201_CREATED)
def publier(data: TrajetIn, db: Session = Depends(get_db), user: Utilisateur = Depends(utilisateur_courant)):
    if data.date_heure <= datetime.now():
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, "La date et l'heure du trajet doivent être à venir")
    t = Trajet(conducteur_id=user.id, ville_depart=data.ville_depart, destination=data.destination,
               date_heure=data.date_heure, nb_places=data.nb_places, places_restantes=data.nb_places,
               prix=data.prix, statut="publie")
    db.add(t)
    db.commit()
    db.refresh(t)
    return vers_sortie(t)


@router.get("", response_model=list[TrajetOut])
def rechercher(
    destination: str | None = Query(default=None, description="Ville de destination"),
    date_trajet: date | None = Query(default=None, alias="date", description="Jour du trajet (AAAA-MM-JJ)"),
    db: Session = Depends(get_db),
):
    """Trajets à venir avec au moins une place libre (EF-07, EF-08)."""
    req = (select(Trajet).options(joinedload(Trajet.conducteur))
           .where(Trajet.statut == "publie", Trajet.places_restantes > 0, Trajet.date_heure > datetime.now()))
    if destination:
        req = req.where(Trajet.destination.ilike(destination.strip()))
    if date_trajet:
        debut = datetime.combine(date_trajet, time.min)
        req = req.where(Trajet.date_heure >= debut, Trajet.date_heure < debut + timedelta(days=1))
    return [vers_sortie(t) for t in db.scalars(req.order_by(Trajet.date_heure)).all()]


@router.post("/{trajet_id}/reservations", response_model=ReservationOut, status_code=status.HTTP_201_CREATED)
def reserver(trajet_id: int, db: Session = Depends(get_db), user: Utilisateur = Depends(utilisateur_courant)):
    """Réserve une place. Le décompte est atomique : jamais plus de réservations que de places (EF-10, EF-11, ENF-07)."""
    t = db.scalar(select(Trajet).options(joinedload(Trajet.conducteur)).where(Trajet.id == trajet_id))
    if t is None or t.statut != "publie" or t.date_heure <= datetime.now():
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Trajet introuvable ou plus disponible")
    if t.conducteur_id == user.id:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Vous ne pouvez pas réserver votre propre trajet")
    deja = db.scalar(select(Reservation.id).where(Reservation.passager_id == user.id,
                                                  Reservation.trajet_id == trajet_id,
                                                  Reservation.statut == "confirmee"))
    if deja:
        raise HTTPException(status.HTTP_409_CONFLICT, "Vous avez déjà réservé une place sur ce trajet")
    # Décrément conditionnel : une seule des demandes simultanées peut prendre la dernière place.
    resultat = db.execute(update(Trajet)
                          .where(Trajet.id == trajet_id, Trajet.statut == "publie", Trajet.places_restantes > 0)
                          .values(places_restantes=Trajet.places_restantes - 1))
    if resultat.rowcount == 0:
        db.rollback()
        raise HTTPException(status.HTTP_409_CONFLICT, "Trajet complet")
    r = Reservation(passager_id=user.id, trajet_id=trajet_id, statut="confirmee")
    db.add(r)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status.HTTP_409_CONFLICT, "Vous avez déjà réservé une place sur ce trajet")
    db.refresh(r)
    db.refresh(t)
    return ReservationOut(id=r.id, statut=r.statut, date_creation=r.date_creation, trajet=vers_sortie(t))
