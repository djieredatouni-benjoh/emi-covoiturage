import { NavLink, Navigate, Outlet, useNavigate } from 'react-router-dom'
import { useAuth } from './auth'

export const Entete = ({ titre, sous }) => (
  <header className="entete"><h1>{titre}</h1>{sous && <p>{sous}</p>}</header>
)

export const Champ = ({ id, label, ...props }) => (
  <div className="champ"><label htmlFor={id}>{label}</label><input id={id} {...props} /></div>
)

export const Message = ({ type = 'erreur', children }) =>
  children ? <div className={`msg ${type}`} role={type === 'erreur' ? 'alert' : 'status'}>{children}</div> : null

export function Protege() {
  const { token, pret } = useAuth()
  if (!pret) return <div className="app" />
  if (!token) return <Navigate to="/connexion" replace />
  return (
    <div className="app">
      <Outlet />
      <nav className="nav" aria-label="Navigation principale">
        {[['/', 'Rechercher'], ['/publier', 'Publier'], ['/reservations', 'Réservations'], ['/profil', 'Profil']].map(([to, t]) => (
          <NavLink key={to} to={to} end={to === '/'}>{t}</NavLink>
        ))}
      </nav>
    </div>
  )
}

export const useRetour = () => { const n = useNavigate(); return () => n(-1) }
