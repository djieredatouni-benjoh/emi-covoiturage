import { useEffect, useState } from 'react'
import { useLocation, useNavigate } from 'react-router-dom'
import { api } from '../api'
import { useAuth } from '../auth'
import { Entete, Message } from '../components'
import { dateCourte, places, prix } from '../format'

export default function MesTrajets() {
  const { token } = useAuth()
  const nav = useNavigate()
  const { state } = useLocation()
  const [liste, setListe] = useState(null)
  const [erreur, setErreur] = useState('')
  const [ok, setOk] = useState(state?.ok ?? '')

  const charger = () => api('/trajets/moi', { token }).then(setListe).catch((e) => setErreur(e.message))
  useEffect(() => { charger() }, [])

  const annuler = async (t) => {
    const n = t.nb_reservations
    if (!window.confirm(n ? `Annuler ce trajet ? ${n} passager${n > 1 ? 's' : ''} sera${n > 1 ? 'ont' : ''} prévenu${n > 1 ? 's' : ''}.` : 'Annuler ce trajet ?')) return
    setErreur(''); setOk('')
    try { await api(`/trajets/${t.id}`, { method: 'DELETE', token }); setOk('Trajet annulé : les passagers ont été prévenus'); charger() }
    catch (e) { setErreur(e.message) }
  }

  return (
    <>
      <Entete titre="Mes trajets" />
      <div className="contenu">
        <Message type="ok">{ok}</Message>
        <Message>{erreur}</Message>
        {liste?.length === 0 && <p className="petit">Vous n’avez publié aucun trajet pour le moment.</p>}
        {liste?.map((t) => {
          const publie = t.statut === 'publie'
          return (
            <div key={t.id} className="carte" style={{ gap: 8 }}>
              <span className="haut"><span>{t.ville_depart} → {t.destination}</span><span>{prix(t.prix)}</span></span>
              <span className="petit">{dateCourte(t.date_heure)}</span>
              <span className={`etat ${publie ? 'ok' : 'annule'}`}>
                {publie ? `Publié · ${t.nb_reservations} réservation${t.nb_reservations > 1 ? 's' : ''} · ${places(t.places_restantes)}` : 'Annulé'}
              </span>
              {publie && (
                <div className="actions">
                  <button className="btn sec" onClick={() => nav(`/trajet/${t.id}/passagers`)}>Passagers</button>
                  <button className="btn sec" disabled={t.nb_reservations > 0} title={t.nb_reservations > 0 ? 'Modification impossible : des places sont réservées' : ''} onClick={() => nav(`/trajet/${t.id}/modifier`)}>Modifier</button>
                  <button className="btn danger" onClick={() => annuler(t)}>Annuler le trajet</button>
                </div>
              )}
            </div>
          )
        })}
      </div>
    </>
  )
}
