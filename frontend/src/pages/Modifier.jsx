import { useEffect, useState } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import { api } from '../api'
import { useAuth } from '../auth'
import { Entete, Message } from '../components'
import TrajetForm from './TrajetForm'

export default function Modifier() {
  const { id } = useParams()
  const { token } = useAuth()
  const nav = useNavigate()
  const [initial, setInitial] = useState(null)
  const [erreur, setErreur] = useState('')
  const [attente, setAttente] = useState(false)

  useEffect(() => {
    api(`/trajets/${id}`, { token }).then((t) => setInitial({
      ville_depart: t.ville_depart, destination: t.destination, date: t.date_heure.slice(0, 10),
      heure: t.date_heure.slice(11, 16), nb_places: String(t.nb_places), prix: String(t.prix),
    })).catch((e) => setErreur(e.message))
  }, [])

  const enregistrer = async (corps) => {
    setErreur(''); setAttente(true)
    try { await api(`/trajets/${id}`, { method: 'PUT', token, body: corps }); nav('/mes-trajets', { state: { ok: 'Trajet modifié' } }) }
    catch (e) { setErreur(e.message) } finally { setAttente(false) }
  }
  return (
    <>
      <Entete titre="Modifier le trajet" />
      {initial
        ? <TrajetForm initial={initial} bouton="Enregistrer les modifications" attente={attente} erreur={erreur} onSubmit={enregistrer} />
        : <div className="contenu"><Message>{erreur}</Message></div>}
    </>
  )
}
