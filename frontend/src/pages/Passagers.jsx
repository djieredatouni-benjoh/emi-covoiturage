import { useEffect, useState } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import { api } from '../api'
import { useAuth } from '../auth'
import { Entete, Message } from '../components'

export default function Passagers() {
  const { id } = useParams()
  const { token } = useAuth()
  const nav = useNavigate()
  const [liste, setListe] = useState(null)
  const [erreur, setErreur] = useState('')
  useEffect(() => { api(`/trajets/${id}/passagers`, { token }).then(setListe).catch((e) => setErreur(e.message)) }, [])
  return (
    <>
      <Entete titre="Passagers du trajet" />
      <div className="contenu">
        <button className="lien" onClick={() => nav(-1)}>← Retour à mes trajets</button>
        <Message>{erreur}</Message>
        {liste?.length === 0 && <p className="petit">Aucun passager n’a encore réservé sur ce trajet.</p>}
        {liste?.map((p) => (
          <div key={p.reservation_id} className="carte">
            <span className="haut"><span>{p.nom}</span></span>
            <span className="petit">{p.telephone ? `Téléphone : ${p.telephone}` : 'Téléphone non renseigné'}</span>
          </div>
        ))}
      </div>
    </>
  )
}
