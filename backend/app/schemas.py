from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field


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
