import { useState } from 'react'
import { Navigate, useNavigate } from 'react-router-dom'
import { useAuth } from '../auth'
import { Champ, Entete, Message } from '../components'

export default function Connexion() {
  const { token, connecter, inscrire } = useAuth()
  const nav = useNavigate()
  const [mode, setMode] = useState('connexion')
  const [f, setF] = useState({ nom: '', email: '', mot_de_passe: '' })
  const [erreur, setErreur] = useState('')
  const [attente, setAttente] = useState(false)
  if (token) return <Navigate to="/" replace />
  const maj = (k) => (e) => setF({ ...f, [k]: e.target.value })

  const envoyer = async (e) => {
    e.preventDefault()
    setErreur(''); setAttente(true)
    try {
      if (mode === 'connexion') await connecter(f.email, f.mot_de_passe)
      else await inscrire({ nom: f.nom, email: f.email, mot_de_passe: f.mot_de_passe })
      nav('/', { replace: true })
    } catch (err) { setErreur(err.message) } finally { setAttente(false) }
  }

  return (
    <div className="app">
      <Entete titre="EMI Covoiturage" sous="Rentre chez toi avec tes camarades" />
      <form className="contenu" onSubmit={envoyer}>
        <div className="onglets" role="tablist">
          <button type="button" role="tab" className={mode === 'connexion' ? 'actif' : ''} onClick={() => setMode('connexion')}>Connexion</button>
          <button type="button" role="tab" className={mode === 'inscription' ? 'actif' : ''} onClick={() => setMode('inscription')}>Inscription</button>
        </div>
        {mode === 'inscription' && <Champ id="nom" label="Nom complet" value={f.nom} onChange={maj('nom')} required minLength={2} autoComplete="name" />}
        <Champ id="email" label="E-mail de l’école" type="email" value={f.email} onChange={maj('email')} required autoComplete="email" placeholder="prenom.nom@emi.ac.ma" />
        <Champ id="mdp" label="Mot de passe" type="password" value={f.mot_de_passe} onChange={maj('mot_de_passe')} required minLength={mode === 'inscription' ? 8 : undefined} autoComplete={mode === 'connexion' ? 'current-password' : 'new-password'} />
        <p className="petit" style={{ margin: 0 }}>Réservé aux élèves : une adresse e-mail de l’école est nécessaire.</p>
        <Message>{erreur}</Message>
        <button className="btn" disabled={attente}>{attente ? 'Patientez…' : mode === 'connexion' ? 'Se connecter' : 'Créer mon compte'}</button>
        <button type="button" className="lien" style={{ textAlign: 'center' }} onClick={() => setMode(mode === 'connexion' ? 'inscription' : 'connexion')}>
          {mode === 'connexion' ? 'Créer un compte' : 'J’ai déjà un compte'}
        </button>
      </form>
    </div>
  )
}
