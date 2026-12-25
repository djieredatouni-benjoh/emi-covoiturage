import { useState } from 'react'
import { api } from '../api'
import { useAuth } from '../auth'
import { Entete } from '../components'
import TrajetForm from './TrajetForm'

export default function Publier() {
  const { token } = useAuth()
  const [erreur, setErreur] = useState('')
  const [ok, setOk] = useState('')
  const [attente, setAttente] = useState(false)

  const publier = async (corps, reinitialiser) => {
    setErreur(''); setOk(''); setAttente(true)
    try {
      await api('/trajets', { method: 'POST', token, body: corps })
      setOk('Trajet publié : il apparaît dans la recherche'); reinitialiser()
    } catch (e) { setErreur(e.message) } finally { setAttente(false) }
  }
  return (
    <>
      <Entete titre="Publier un trajet" />
      <TrajetForm bouton="Publier le trajet" attente={attente} erreur={erreur} ok={ok} onSubmit={publier} />
    </>
  )
}
