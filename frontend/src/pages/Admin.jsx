import { useEffect, useState } from 'react'
import { Navigate } from 'react-router-dom'
import { api } from '../api'
import { useAuth } from '../auth'
import { Entete, Message } from '../components'
import { dateCourte } from '../format'

export default function Admin() {
  const { token, user } = useAuth()
  const [onglet, setOnglet] = useState('trajets')
  const [trajets, setTrajets] = useState([])
  const [comptes, setComptes] = useState([])
  const [erreur, setErreur] = useState('')
  const [ok, setOk] = useState('')
  const charger = () => {
    api('/admin/trajets', { token }).then(setTrajets).catch((e) => setErreur(e.message))
    api('/admin/utilisateurs', { token }).then(setComptes).catch((e) => setErreur(e.message))
  }
  useEffect(() => { if (user?.role === 'administrateur') charger() }, [user])
  if (user && user.role !== 'administrateur') return <Navigate to="/" replace />

  const supprimer = async (chemin, texte) => {
    if (!window.confirm(texte)) return
    setErreur(''); setOk('')
    try { await api(chemin, { method: 'DELETE', token }); setOk('Suppression effectuée'); charger() } catch (e) { setErreur(e.message) }
  }
  return (
    <>
      <Entete titre="Administration" />
      <div className="contenu">
        <div className="onglets">
          <button className={onglet === 'trajets' ? 'actif' : ''} onClick={() => setOnglet('trajets')}>Trajets</button>
          <button className={onglet === 'comptes' ? 'actif' : ''} onClick={() => setOnglet('comptes')}>Comptes</button>
        </div>
        <Message type="ok">{ok}</Message>
        <Message>{erreur}</Message>
        {onglet === 'trajets' && trajets.map((t) => (
          <div key={t.id} className="carte" style={{ gap: 8 }}>
            <span className="haut"><span>{t.ville_depart} → {t.destination}</span></span>
            <span className="petit">{dateCourte(t.date_heure)} · {t.conducteur_nom} · {t.statut === 'publie' ? 'Publié' : 'Annulé'}</span>
            {t.statut === 'publie' && <button className="btn danger" onClick={() => supprimer(`/admin/trajets/${t.id}`, 'Supprimer ce trajet ? Les passagers seront prévenus.')}>Supprimer le trajet</button>}
          </div>
        ))}
        {onglet === 'comptes' && comptes.map((u) => (
          <div key={u.id} className="carte" style={{ gap: 8 }}>
            <span className="haut"><span>{u.nom}</span></span>
            <span className="petit">{u.email} · {u.role === 'administrateur' ? 'Administrateur' : 'Élève'}</span>
            {u.role !== 'administrateur' && <button className="btn danger" onClick={() => supprimer(`/admin/utilisateurs/${u.id}`, `Supprimer le compte de ${u.nom} ainsi que ses trajets et réservations ?`)}>Supprimer le compte</button>}
          </div>
        ))}
      </div>
    </>
  )
}
