import { useEffect, useState } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import { api } from '../api'
import { useAuth } from '../auth'
import { Entete, Message } from '../components'
import { dateCourte, prix } from '../format'

export default function Detail() {
  const { id } = useParams()
  const { token } = useAuth()
  const nav = useNavigate()
  const [t, setT] = useState(null)
  const [erreur, setErreur] = useState('')
  const [attente, setAttente] = useState(false)

  useEffect(() => { api(`/trajets/${id}`, { token }).then(setT).catch((e) => setErreur(e.message)) }, [id])

  const reserver = async () => {
    setErreur(''); setAttente(true)
    try {
      await api(`/trajets/${id}/reservations`, { method: 'POST', token })
      nav('/reservations', { state: { ok: 'Réservation confirmée' } })
    } catch (e) { setErreur(e.message) } finally { setAttente(false) }
  }

  const lignes = t && [['Départ', t.ville_depart], ['Destination', t.destination], ['Date et heure', dateCourte(t.date_heure)],
    ['Prix par place', prix(t.prix)], ['Places restantes', t.places_restantes], ['Conducteur', t.conducteur_nom],
    ...(t.conducteur_telephone ? [['Téléphone du conducteur', t.conducteur_telephone]] : [])]
  return (
    <>
      <Entete titre="Détail du trajet" />
      <div className="contenu">
        <button className="lien" onClick={() => nav(-1)}>← Retour</button>
        {lignes && <div className="detail">{lignes.map(([k, v]) => <div key={k}><span>{k}</span><strong>{v}</strong></div>)}</div>}
        {t && !t.conducteur_telephone && <p className="petit" style={{ margin: 0 }}>Le numéro de téléphone du conducteur s’affiche après la réservation.</p>}
        <Message>{erreur}</Message>
        {t && (t.statut !== 'publie'
          ? <Message>Ce trajet a été annulé.</Message>
          : t.est_conducteur
            ? <button className="btn sec" onClick={() => nav('/mes-trajets')}>C’est votre trajet : gérer mes trajets</button>
            : t.ma_reservation_id
              ? <button className="btn sec" onClick={() => nav('/reservations')}>Vous avez réservé : voir mes réservations</button>
              : <button className="btn" onClick={reserver} disabled={attente || t.places_restantes === 0}>
                  {t.places_restantes === 0 ? 'Trajet complet' : attente ? 'Réservation…' : 'Réserver une place'}
                </button>)}
      </div>
    </>
  )
}
