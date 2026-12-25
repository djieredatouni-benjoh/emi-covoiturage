import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { api } from '../api'
import { useAuth } from '../auth'
import { Champ, Entete, Message } from '../components'

export default function Profil() {
  const { token, user, deconnecter } = useAuth()
  const [f, setF] = useState({ nom: '', ville_origine: '', telephone: '' })
  const [email, setEmail] = useState('')
  const [erreur, setErreur] = useState('')
  const [ok, setOk] = useState('')
  const [attente, setAttente] = useState(false)
  const maj = (k) => (e) => setF({ ...f, [k]: e.target.value })

  useEffect(() => {
    api('/profil', { token }).then((p) => { setEmail(p.email); setF({ nom: p.nom, ville_origine: p.ville_origine ?? '', telephone: p.telephone ?? '' }) })
      .catch((e) => setErreur(e.message))
  }, [])

  const enregistrer = async (e) => {
    e.preventDefault()
    setErreur(''); setOk(''); setAttente(true)
    try {
      await api('/profil', { method: 'PUT', token, body: { nom: f.nom, ville_origine: f.ville_origine || null, telephone: f.telephone || null } })
      setOk('Profil enregistré')
    } catch (err) { setErreur(err.message) } finally { setAttente(false) }
  }

  return (
    <>
      <Entete titre="Mon profil" />
      <form className="contenu" onSubmit={enregistrer}>
        <Champ id="email" label="E-mail de l’école" value={email} readOnly disabled />
        <Champ id="nom" label="Nom" value={f.nom} onChange={maj('nom')} required minLength={2} />
        <Champ id="ville" label="Ville d’origine" value={f.ville_origine} onChange={maj('ville_origine')} />
        <Champ id="tel" label="Téléphone" type="tel" value={f.telephone} onChange={maj('telephone')} placeholder="+212600000000" />
        <p className="petit" style={{ margin: 0 }}>Votre numéro n’est visible que par la personne avec qui vous avez une réservation en cours.</p>
        <Message>{erreur}</Message>
        <Message type="ok">{ok}</Message>
        <button className="btn" disabled={attente}>{attente ? 'Enregistrement…' : 'Enregistrer'}</button>
        {user?.role === 'administrateur' && <Link className="btn sec" style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', textDecoration: 'none' }} to="/admin">Espace administrateur</Link>}
        <button type="button" className="btn sec" onClick={deconnecter}>Se déconnecter</button>
      </form>
    </>
  )
}
