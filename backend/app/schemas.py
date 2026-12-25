from datetime import datetime

import re

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


class InscriptionIn(BaseModel):
    nom: str = Field(min_length=2, max_length=100)
    email: EmailStr
    mot_de_passe: str = Field(min_length=8, max_length=72)
    ville_origine: str | None = Field(default=None, max_length=100)
    telephone: str | None = Field(default=None, max_length=30)


class ConnexionIn(BaseModel):
    email: EmailStr
    mot_de_passe: str = Field(max_length=72)


class UtilisateurOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    nom: str
    email: EmailStr
    ville_origine: str | None
    role: str


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"


class TrajetIn(BaseModel):
    ville_depart: str = Field(min_length=2, max_length=100)
    destination: str = Field(min_length=2, max_length=100)
    date_heure: datetime
    nb_places: int = Field(ge=1, le=8)
    prix: float = Field(ge=0)


class TrajetOut(BaseModel):
    # Le téléphone n'est volontairement jamais exposé ici (ENF-06)
    model_config = ConfigDict(from_attributes=True)
    id: int
    conducteur_id: int
    conducteur_nom: str
    ville_depart: str
    destination: str
    date_heure: datetime
    nb_places: int
    places_restantes: int
    prix: float
    statut: str


class ReservationOut(BaseModel):
    id: int
    statut: str
    date_creation: datetime
    trajet: TrajetOut


class TrajetDetailOut(TrajetOut):
    conducteur_telephone: str | None = None  # visible seulement avec une réservation en cours (ENF-06)
    ma_reservation_id: int | None = None
    est_conducteur: bool = False


class MonTrajetOut(TrajetOut):
    nb_reservations: int


class PassagerOut(BaseModel):
    reservation_id: int
    passager_id: int
    nom: str
    telephone: str | None


class NotificationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    type: str
    message: str
    lue: bool
    date_creation: datetime


class ProfilOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    nom: str
    email: EmailStr
    ville_origine: str | None
    telephone: str | None
    role: str


class ProfilIn(BaseModel):
    nom: str = Field(min_length=2, max_length=100)
    ville_origine: str | None = Field(default=None, max_length=100)
    telephone: str | None = None

    @field_validator("telephone")
    @classmethod
    def verifier_telephone(cls, v):
        if v is None or not v.strip():
            return None
        v = v.strip()
        if not re.fullmatch(r"\+?[0-9 ]{8,15}", v):
            raise ValueError("Numéro de téléphone invalide")
        return v


class AdminUtilisateurOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    nom: str
    email: EmailStr
    role: str
