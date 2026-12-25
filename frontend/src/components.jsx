import { createContext, useCallback, useContext, useEffect, useState } from 'react'
import { Link, NavLink, Navigate, Outlet, useNavigate } from 'react-router-dom'
import { api } from './api'
import { useAuth } from './auth'

const NotifCtx = createContext(null)
export const useNotif = () => useContext(NotifCtx)

export const Entete = ({ titre, sous }) => {
  const notif = useNotif()
  return (
    <header className="entete">
      <h1>{titre}</h1>{sous && <p>{sous}</p>}
      {notif && (
        <Link className="cloche" to="/notifications" aria-label={`Notifications, ${notif.nonLues} non lues`}>
          Notifications{notif.nonLues > 0 && <span className="badge">{notif.nonLues}</span>}
        </Link>
      )}
    </header>
  )
}

export const Champ = ({ id, label, ...props }) => (
  <div className="champ"><label htmlFor={id}>{label}</label><input id={id} {...props} /></div>
)

export const Message = ({ type = 'erreur', children }) =>
  children ? <div className={`msg ${type}`} role={type === 'erreur' ? 'alert' : 'status'}>{children}</div> : null

export function Protege() {
  const { token, pret } = useAuth()
  const [nonLues, setNonLues] = useState(0)
  const actualiser = useCallback(() => {
    if (token) api('/notifications/non-lues', { token }).then((r) => setNonLues(r.non_lues)).catch(() => {})
  }, [token])
  useEffect(() => { // actualisation toutes les 30 secondes (délai d'une minute de US-10)
    actualiser()
    const id = setInterval(actualiser, 30000)
    return () => clearInterval(id)
  }, [actualiser])
  if (!pret) return <div className="app" />
  if (!token) return <Navigate to="/connexion" replace />
  return (
    <NotifCtx.Provider value={{ nonLues, actualiser }}>
    <div className="app">
      <Outlet />
      <nav className="nav" aria-label="Navigation principale">
        {[['/', 'Rechercher'], ['/publier', 'Publier'], ['/mes-trajets', 'Mes trajets'], ['/reservations', 'Réservations'], ['/profil', 'Profil']].map(([to, t]) => (
          <NavLink key={to} to={to} end={to === '/'}>{t}</NavLink>
        ))}
      </nav>
    </div>
    </NotifCtx.Provider>
  )
}

export const useRetour = () => { const n = useNavigate(); return () => n(-1) }
