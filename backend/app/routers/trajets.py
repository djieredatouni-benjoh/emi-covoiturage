from datetime import date, datetime, time, timedelta

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, joinedload

from ..database import get_db
from ..models import Reservation, Trajet, Utilisateur
from ..schemas import (MonTrajetOut, PassagerOut, ReservationOut, TrajetDetailOut, TrajetIn, TrajetOut)
from ..security import utilisateur_courant
from ..services import libelle_trajet, notifier

router = APIRouter(prefix="/trajets", tags=["Trajets"])


def vers_sortie(t: Trajet) -> TrajetOut:
    return TrajetOut(id=t.id, conducteur_id=t.conducteur_id, conducteur_nom=t.conducteur.nom,
                     ville_depart=t.ville_depart, destination=t.destination, date_heure=t.date_heure,
                     nb_places=t.nb_places, places_restantes=t.places_restantes,
                     prix=float(t.prix), statut=t.statut)


def trajet_du_conducteur(db: Session, trajet_id: int, user: Utilisateur) -> Trajet:
    t = db.scalar(select(Trajet).options(joinedload(Trajet.conducteur)).where(Trajet.id == trajet_id))
    if t is None or t.conducteur_id != user.id:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Trajet introuvable")
    return t


def verifier_date_future(d: datetime):
    if d <= datetime.now():
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, "La date et l'heure du trajet doivent être à venir")


@router.post("", response_model=TrajetOut, status_code=status.HTTP_201_CREATED, summary="Publier un trajet (US-02)")
def publier(data: TrajetIn, db: Session = Depends(get_db), user: Utilisateur = Depends(utilisateur_courant)):
    verifier_date_future(data.date_heure)
    t = Trajet(conducteur_id=user.id, ville_depart=data.ville_depart, destination=data.destination,
               date_heure=data.date_heure, nb_places=data.nb_places, places_restantes=data.nb_places,
               prix=data.prix, statut="publie")
    db.add(t)
    db.commit()
    db.refresh(t)
    return vers_sortie(t)


@router.get("", response_model=list[TrajetOut], summary="Rechercher des trajets (US-03)")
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


@router.get("/moi", response_model=list[MonTrajetOut], summary="Mes trajets de conducteur")
def mes_trajets(db: Session = Depends(get_db), user: Utilisateur = Depends(utilisateur_courant)):
    trajets = db.scalars(select(Trajet).options(joinedload(Trajet.conducteur))
                         .where(Trajet.conducteur_id == user.id).order_by(Trajet.date_heure.desc())).all()
    comptes = dict(db.execute(select(Reservation.trajet_id, func.count())
                              .where(Reservation.trajet_id.in_([t.id for t in trajets]), Reservation.statut == "confirmee")
                              .group_by(Reservation.trajet_id)).all()) if trajets else {}
    return [MonTrajetOut(**vers_sortie(t).model_dump(), nb_reservations=comptes.get(t.id, 0)) for t in trajets]


@router.get("/{trajet_id}", response_model=TrajetDetailOut, summary="Détail d'un trajet (US-04)")
def detail(trajet_id: int, db: Session = Depends(get_db), user: Utilisateur = Depends(utilisateur_courant)):
    t = db.scalar(select(Trajet).options(joinedload(Trajet.conducteur)).where(Trajet.id == trajet_id))
    if t is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Trajet introuvable")
    resa = db.scalar(select(Reservation.id).where(Reservation.trajet_id == trajet_id,
                                                  Reservation.passager_id == user.id, Reservation.statut == "confirmee"))
    est_conducteur = t.conducteur_id == user.id
    if t.statut != "publie" and not est_conducteur and not resa:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Trajet introuvable ou annulé")
    # ENF-06 : le téléphone n'est visible qu'entre le conducteur et un passager ayant une réservation en cours
    tel = t.conducteur.telephone if (resa or est_conducteur) else None
    return TrajetDetailOut(**vers_sortie(t).model_dump(), conducteur_telephone=tel,
                           ma_reservation_id=resa, est_conducteur=est_conducteur)


@router.put("/{trajet_id}", response_model=TrajetOut, summary="Modifier un trajet sans réservation (US-08)")
def modifier(trajet_id: int, data: TrajetIn, db: Session = Depends(get_db), user: Utilisateur = Depends(utilisateur_courant)):
    t = trajet_du_conducteur(db, trajet_id, user)
    if t.statut != "publie":
        raise HTTPException(status.HTTP_409_CONFLICT, "Un trajet annulé ne peut pas être modifié")
    verifier_date_future(data.date_heure)
    # Modification conditionnelle : refusée dès qu'une place a été réservée (aucune place prise)
    res = db.execute(update(Trajet).where(Trajet.id == trajet_id, Trajet.places_restantes == Trajet.nb_places)
                     .values(ville_depart=data.ville_depart, destination=data.destination, date_heure=data.date_heure,
                             nb_places=data.nb_places, places_restantes=data.nb_places, prix=data.prix))
    if res.rowcount == 0:
        db.rollback()
        raise HTTPException(status.HTTP_409_CONFLICT, "Ce trajet a déjà des réservations : il ne peut plus être modifié")
    db.commit()
    db.refresh(t)
    return vers_sortie(t)


@router.delete("/{trajet_id}", response_model=TrajetOut, summary="Annuler un trajet publié (US-07)")
def annuler_trajet(trajet_id: int, db: Session = Depends(get_db), user: Utilisateur = Depends(utilisateur_courant)):
    """Le trajet disparaît de la recherche, ses réservations sont annulées et les passagers notifiés (EF-06)."""
    t = trajet_du_conducteur(db, trajet_id, user)
    if t.statut == "annule":
        raise HTTPException(status.HTTP_409_CONFLICT, "Ce trajet est déjà annulé")
    t.statut = "annule"
    reservations = db.scalars(select(Reservation).where(Reservation.trajet_id == trajet_id,
                                                        Reservation.statut == "confirmee")).all()
    for r in reservations:
        r.statut = "annulee_conducteur"
        notifier(db, r.passager_id, "trajet_annule",
                 f"Le trajet {libelle_trajet(t)} a été annulé par {t.conducteur.nom}.")
    db.commit()
    db.refresh(t)
    return vers_sortie(t)


@router.get("/{trajet_id}/passagers", response_model=list[PassagerOut], summary="Passagers d'un trajet (US-09)")
def passagers(trajet_id: int, db: Session = Depends(get_db), user: Utilisateur = Depends(utilisateur_courant)):
    t = db.get(Trajet, trajet_id)
    if t is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Trajet introuvable")
    if t.conducteur_id != user.id:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Seul le conducteur peut consulter la liste des passagers")
    lignes = db.execute(select(Reservation.id, Utilisateur.id, Utilisateur.nom, Utilisateur.telephone)
                        .join(Utilisateur, Utilisateur.id == Reservation.passager_id)
                        .where(Reservation.trajet_id == trajet_id, Reservation.statut == "confirmee")
                        .order_by(Reservation.date_creation)).all()
    return [PassagerOut(reservation_id=r, passager_id=p, nom=n, telephone=tel) for r, p, n, tel in lignes]


@router.post("/{trajet_id}/reservations", response_model=ReservationOut, status_code=status.HTTP_201_CREATED,
             summary="Réserver une place (US-05)")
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
    resultat = db.execute(update(Trajet)
                          .where(Trajet.id == trajet_id, Trajet.statut == "publie", Trajet.places_restantes > 0)
                          .values(places_restantes=Trajet.places_restantes - 1))
    if resultat.rowcount == 0:
        db.rollback()
        raise HTTPException(status.HTTP_409_CONFLICT, "Trajet complet")
    r = Reservation(passager_id=user.id, trajet_id=trajet_id, statut="confirmee")
    db.add(r)
    notifier(db, t.conducteur_id, "reservation", f"{user.nom} a réservé une place sur {libelle_trajet(t)}.")
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status.HTTP_409_CONFLICT, "Vous avez déjà réservé une place sur ce trajet")
    db.refresh(r)
    db.refresh(t)
    return ReservationOut(id=r.id, statut=r.statut, date_creation=r.date_creation, trajet=vers_sortie(t))
