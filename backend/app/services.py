from datetime import datetime

from sqlalchemy.orm import Session

from .models import Notification, Trajet


def libelle_trajet(t: Trajet) -> str:
    d: datetime = t.date_heure
    return f"{t.ville_depart} vers {t.destination} le {d:%d/%m} à {d:%H}h{d:%M}"


def notifier(db: Session, destinataire_id: int, type_: str, message: str) -> None:
    db.add(Notification(destinataire_id=destinataire_id, type=type_, message=message))
