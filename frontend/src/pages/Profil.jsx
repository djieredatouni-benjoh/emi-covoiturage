import { useAuth } from '../auth'
import { Entete } from '../components'

export default function Profil() {
  const { user, deconnecter } = useAuth()
  return (
    <>
      <Entete titre="Mon profil" />
      <div className="contenu">
        {user && (
          <div className="detail">
            <div><span>Nom</span><strong>{user.nom}</strong></div>
            <div><span>E-mail</span><strong>{user.email}</strong></div>
          </div>
        )}
        <button className="btn sec" onClick={deconnecter}>Se déconnecter</button>
      </div>
    </>
  )
}
