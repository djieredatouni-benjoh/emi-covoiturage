from datetime import datetime

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Index, Integer, Numeric, String, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base


class Utilisateur(Base):
    __tablename__ = "utilisateur"

    id: Mapped[int] = mapped_column(primary_key=True)
    nom: Mapped[str] = mapped_column(String(100))
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    mot_de_passe_hache: Mapped[str] = mapped_column(String(255))
    ville_origine: Mapped[str | None] = mapped_column(String(100), nullable=True)
    telephone: Mapped[str | None] = mapped_column(String(30), nullable=True)
    role: Mapped[str] = mapped_column(String(20), default="eleve")  # eleve ou administrateur


class Trajet(Base):
    __tablename__ = "trajet"
    __table_args__ = (
        CheckConstraint("nb_places >= 1", name="ck_trajet_nb_places"),
        CheckConstraint("places_restantes >= 0 AND places_restantes <= nb_places", name="ck_trajet_places_restantes"),
        CheckConstraint("prix >= 0", name="ck_trajet_prix"),
        Index("ix_trajet_recherche", "destination", "date_heure"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    conducteur_id: Mapped[int] = mapped_column(ForeignKey("utilisateur.id"))
    ville_depart: Mapped[str] = mapped_column(String(100))
    destination: Mapped[str] = mapped_column(String(100))
    date_heure: Mapped[datetime] = mapped_column(DateTime)
    nb_places: Mapped[int] = mapped_column(Integer)
    places_restantes: Mapped[int] = mapped_column(Integer)
    prix: Mapped[float] = mapped_column(Numeric(8, 2))
    statut: Mapped[str] = mapped_column(String(20), default="publie")  # publie ou annule

    conducteur: Mapped["Utilisateur"] = relationship()


class Reservation(Base):
    __tablename__ = "reservation"
    __table_args__ = (
        # une seule réservation confirmée par passager et par trajet
        Index(
            "uq_reservation_active", "passager_id", "trajet_id", unique=True,
            postgresql_where=text("statut = 'confirmee'"), sqlite_where=text("statut = 'confirmee'"),
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    passager_id: Mapped[int] = mapped_column(ForeignKey("utilisateur.id"), index=True)
    trajet_id: Mapped[int] = mapped_column(ForeignKey("trajet.id"), index=True)
    statut: Mapped[str] = mapped_column(String(20), default="confirmee")  # confirmee ou annulee
    date_creation: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)

    trajet: Mapped["Trajet"] = relationship()


class Notification(Base):
    __tablename__ = "notification"

    id: Mapped[int] = mapped_column(primary_key=True)
    destinataire_id: Mapped[int] = mapped_column(ForeignKey("utilisateur.id"), index=True)
    type: Mapped[str] = mapped_column(String(30))
    message: Mapped[str] = mapped_column(String(500))
    lue: Mapped[bool] = mapped_column(default=False)
    date_creation: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
