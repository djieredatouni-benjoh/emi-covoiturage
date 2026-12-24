import { useState } from 'react'
import { api } from '../api'
import { useAuth } from '../auth'
import { Champ, Entete, Message } from '../components'

const VIDE = { ville_depart: 'Rabat', destination: '', date: '', heure: '', nb_places: '3', prix: '' }

export default function Publier() {
  const { token } = useAuth()
  const [f, setF] = useState(VIDE)
  const [erreur, setErreur] = useState('')
  const [ok, setOk] = useState('')
  const [attente, setAttente] = useState(false)
  const maj = (k) => (e) => setF({ ...f, [k]: e.target.value })

  const envoyer = async (e) => {
    e.preventDefault()
    setErreur(''); setOk(''); setAttente(true)
    try {
      await api('/trajets', { method: 'POST', token, body: {
        ville_depart: f.ville_depart.trim(), destination: f.destination.trim(),
        date_heure: `${f.date}T${f.heure}:00`, nb_places: Number(f.nb_places), prix: Number(f.prix) } })
      setOk('Trajet publié : il apparaît dans la recherche'); setF(VIDE)
    } catch (err) { setErreur(err.message) } finally { setAttente(false) }
  }

  return (
    <>
      <Entete titre="Publier un trajet" />
      <form className="contenu" onSubmit={envoyer}>
        <Champ id="dep" label="Ville de départ" value={f.ville_depart} onChange={maj('ville_depart')} required minLength={2} />
        <Champ id="des" label="Destination" value={f.destination} onChange={maj('destination')} required minLength={2} placeholder="Casablanca" />
        <div className="ligne">
          <Champ id="dt" label="Date" type="date" value={f.date} onChange={maj('date')} required />
          <Champ id="h" label="Heure" type="time" value={f.heure} onChange={maj('heure')} required />
        </div>
        <div className="ligne">
          <Champ id="n" label="Places" type="number" min="1" max="8" value={f.nb_places} onChange={maj('nb_places')} required />
          <Champ id="p" label="Prix par place (MAD)" type="number" min="0" step="1" value={f.prix} onChange={maj('prix')} required />
        </div>
        <Message>{erreur}</Message>
        <Message type="ok">{ok}</Message>
        <button className="btn" disabled={attente}>{attente ? 'Publication…' : 'Publier le trajet'}</button>
      </form>
    </>
  )
}
