import { useState } from 'react'
import { Champ, Message } from '../components'

export const VIDE = { ville_depart: 'Rabat', destination: '', date: '', heure: '', nb_places: '3', prix: '' }

// Formulaire commun à la publication (US-02) et à la modification (US-08)
export default function TrajetForm({ initial = VIDE, bouton, attente, erreur, ok, onSubmit }) {
  const [f, setF] = useState(initial)
  const maj = (k) => (e) => setF({ ...f, [k]: e.target.value })
  const envoyer = (e) => {
    e.preventDefault()
    onSubmit({
      ville_depart: f.ville_depart.trim(), destination: f.destination.trim(),
      date_heure: `${f.date}T${f.heure}:00`, nb_places: Number(f.nb_places), prix: Number(f.prix),
    }, () => setF(VIDE))
  }
  return (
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
      <button className="btn" disabled={attente}>{attente ? 'Enregistrement…' : bouton}</button>
    </form>
  )
}
