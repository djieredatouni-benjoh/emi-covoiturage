import { useEffect, useState } from 'react'
import { useLocation, useNavigate, useParams } from 'react-router-dom'
import { api } from '../api'
import { useAuth } from '../auth'
import { Entete, Message } from '../components'
import { dateCourte, prix } from '../format'

export default function Detail() {
  const { id } = useParams()
  const { state } = useLocation()
  const { token } = useAuth()
  const nav = useNavigate()
  const [t, setT] = useState(state?.trajet ?? null)
  const [erreur, setErreur] = useState('')
  const [attente, setAttente] = useState(false)

  useEffect(() => { // rechargement de la page : on retrouve le trajet dans la liste
    if (t) return
    api('/trajets').then((l) => {
      const trouve = l.find((x) => String(x.id) === id)
      trouve ? setT(trouve) : setErreur('Ce trajet n’est plus disponible')
    }).catch((e) => setErreur(e.message))
  }, [])

  const reserver = async () => {
    setErreur(''); setAttente(true)
    try {
      await api(`/trajets/${id}/reservations`, { method: 'POST', token })
      nav('/reservations', { state: { ok: 'Réservation confirmée' } })
    } catch (e) { setErreur(e.message) } finally { setAttente(false) }
  }

  const lignes = t && [['Départ', t.ville_depart], ['Destination', t.destination], ['Date et heure', dateCourte(t.date_heure)],
    ['Prix par place', prix(t.prix)], ['Places restantes', t.places_restantes], ['Conducteur', t.conducteur_nom]]
  return (
    <>
      <Entete titre="Détail du trajet" />
      <div className="contenu">
        <button className="lien" onClick={() => nav(-1)}>← Retour aux résultats</button>
        {lignes && (
          <div className="detail">{lignes.map(([k, v]) => <div key={k}><span>{k}</span><strong>{v}</strong></div>)}</div>
        )}
        <p className="petit" style={{ margin: 0 }}>Le numéro de téléphone du conducteur s’affiche après la réservation.</p>
        <Message>{erreur}</Message>
        {t && <button className="btn" onClick={reserver} disabled={attente}>{attente ? 'Réservation…' : 'Réserver une place'}</button>}
      </div>
    </>
  )
}
