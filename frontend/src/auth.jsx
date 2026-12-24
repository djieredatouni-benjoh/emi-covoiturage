import { createContext, useContext, useEffect, useState } from 'react'
import { api } from './api'

const Ctx = createContext(null)
export const useAuth = () => useContext(Ctx)

export function AuthProvider({ children }) {
  const [token, setToken] = useState(() => localStorage.getItem('emi_token'))
  const [user, setUser] = useState(null)
  const [pret, setPret] = useState(!token)

  useEffect(() => {
    if (!token) { setUser(null); setPret(true); return }
    api('/auth/moi', { token })
      .then(setUser)
      .catch(() => { localStorage.removeItem('emi_token'); setToken(null) })
      .finally(() => setPret(true))
  }, [token])

  const connecter = async (email, mot_de_passe) => {
    const r = await api('/auth/connexion', { method: 'POST', body: { email, mot_de_passe } })
    localStorage.setItem('emi_token', r.access_token)
    setToken(r.access_token)
  }
  const inscrire = async (donnees) => {
    await api('/auth/inscription', { method: 'POST', body: donnees })
    await connecter(donnees.email, donnees.mot_de_passe)
  }
  const deconnecter = async () => {
    try { await api('/auth/deconnexion', { method: 'POST', token }) } catch { /* jeton déjà expiré */ }
    localStorage.removeItem('emi_token')
    setToken(null)
  }
  return <Ctx.Provider value={{ token, user, pret, connecter, inscrire, deconnecter }}>{children}</Ctx.Provider>
}
