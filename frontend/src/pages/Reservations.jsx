import { useEffect, useState } from 'react'
import { useLocation } from 'react-router-dom'
import { api } from '../api'
import { useAuth } from '../auth'
import { Entete, Message } from '../components'
import { dateCourte, prix } from '../format'

export default function Reservations() {
  const { token } = useAuth()
  const { state } = useLocation()
  const [liste, setListe] = useState(null)
  const [erreur, setErreur] = useState('')
  const [ok, setOk] = useState(state?.ok ?? '')

  const charger = () => api('/reservations', { token }).then(setListe).catch((e) => setErreur(e.message))
  useEffect(() => { charger() }, [])

  const annuler = async (r) => {
    if (!window.confirm('Annuler cette réservation ?')) return
    setErreur(''); setOk('')
    try { await api(`/reservations/${r.id}`, { method: 'DELETE', token }); setOk('Réservation annulée : la place est de nouveau disponible'); charger() }
    catch (e) { setErreur(e.message) }
  }

  return (
    <>
      <Entete titre="Mes réservations" />
      <div className="contenu">
        <Message type="ok">{ok}</Message>
        <Message>{erreur}</Message>
        {liste?.length === 0 && <p className="petit">Vous n’avez aucune réservation pour le moment.</p>}
        {liste?.map((r) => (
          <div key={r.id} className="carte" style={{ gap: 8 }}>
            <span className="haut"><span>{r.trajet.ville_depart} → {r.trajet.destination}</span><span>{prix(r.trajet.prix)}</span></span>
            <span className="petit">{dateCourte(r.trajet.date_heure)} · {r.trajet.conducteur_nom}</span>
            <span style={{ fontSize: 13, fontWeight: 600 }}>{{ confirmee: 'Confirmée', annulee: 'Annulée', annulee_conducteur: 'Annulée par le conducteur' }[r.statut] ?? r.statut}</span>
            {r.statut === 'confirmee' && <button className="btn sec" onClick={() => annuler(r)}>Annuler la réservation</button>}
          </div>
        ))}
      </div>
    </>
  )
}
