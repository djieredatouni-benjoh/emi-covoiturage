import { useEffect, useState } from 'react'
import { api } from '../api'
import { useAuth } from '../auth'
import { Entete, Message, useNotif } from '../components'
import { dateCourte } from '../format'

export default function Notifications() {
  const { token } = useAuth()
  const notif = useNotif()
  const [liste, setListe] = useState(null)
  const [erreur, setErreur] = useState('')
  const charger = () => api('/notifications', { token }).then(setListe).catch((e) => setErreur(e.message))
  useEffect(() => { charger() }, [])
  const toutLire = async () => { await api('/notifications/lues', { method: 'POST', token }); await charger(); notif?.actualiser() }
  return (
    <>
      <Entete titre="Notifications" />
      <div className="contenu">
        <Message>{erreur}</Message>
        {liste?.some((n) => !n.lue) && <button className="btn sec" onClick={toutLire}>Tout marquer comme lu</button>}
        {liste?.length === 0 && <p className="petit">Aucune notification pour le moment.</p>}
        {liste?.map((n) => (
          <div key={n.id} className={`carte ${n.lue ? '' : 'nonlue'}`}>
            <span style={{ fontWeight: n.lue ? 400 : 600 }}>{n.message}</span>
            <span className="petit">{dateCourte(n.date_creation)}</span>
          </div>
        ))}
      </div>
    </>
  )
}
