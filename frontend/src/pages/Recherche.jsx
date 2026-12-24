import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { api } from '../api'
import { Champ, Entete, Message } from '../components'
import { dateCourte, places, prix } from '../format'

export default function Recherche() {
  const nav = useNavigate()
  const [destination, setDestination] = useState('')
  const [date, setDate] = useState('')
  const [trajets, setTrajets] = useState(null)
  const [erreur, setErreur] = useState('')
  const [attente, setAttente] = useState(false)

  const chercher = async () => {
    setErreur(''); setAttente(true)
    const q = new URLSearchParams()
    if (destination.trim()) q.set('destination', destination.trim())
    if (date) q.set('date', date)
    try { setTrajets(await api('/trajets' + (q.toString() ? `?${q}` : ''))) }
    catch (e) { setErreur(e.message) } finally { setAttente(false) }
  }
  useEffect(() => { chercher() }, []) // liste initiale : tous les trajets à venir

  return (
    <>
      <Entete titre="Rechercher un trajet" />
      <div className="contenu">
        <form style={{ display: 'contents' }} onSubmit={(e) => { e.preventDefault(); chercher() }}>
          <Champ id="dest" label="Destination" value={destination} onChange={(e) => setDestination(e.target.value)} placeholder="Casablanca" />
          <Champ id="date" label="Date" type="date" value={date} onChange={(e) => setDate(e.target.value)} />
          <button className="btn" disabled={attente}>{attente ? 'Recherche…' : 'Rechercher'}</button>
        </form>
        <Message>{erreur}</Message>
        {trajets && (
          <h2 style={{ margin: '6px 0 0', fontSize: 15 }}>
            {trajets.length === 0 ? 'Aucun trajet disponible' : trajets.length === 1 ? '1 trajet disponible' : `${trajets.length} trajets disponibles`}
          </h2>
        )}
        {trajets?.map((t) => (
          <button key={t.id} className="carte" onClick={() => nav(`/trajet/${t.id}`, { state: { trajet: t } })}>
            <span className="haut"><span>{t.ville_depart} → {t.destination}</span><span>{prix(t.prix)}</span></span>
            <span className="petit">{dateCourte(t.date_heure)} · {t.conducteur_nom}</span>
            <span style={{ fontSize: 13 }}>{places(t.places_restantes)}</span>
          </button>
        ))}
      </div>
    </>
  )
}
