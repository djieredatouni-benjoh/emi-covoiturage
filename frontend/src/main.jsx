import React from 'react'
import { createRoot } from 'react-dom/client'
import { BrowserRouter, Route, Routes } from 'react-router-dom'
import { AuthProvider } from './auth'
import { Protege } from './components'
import Connexion from './pages/Connexion'
import Recherche from './pages/Recherche'
import Detail from './pages/Detail'
import Publier from './pages/Publier'
import Reservations from './pages/Reservations'
import Profil from './pages/Profil'
import './styles.css'

createRoot(document.getElementById('root')).render(
  <React.StrictMode>
    <BrowserRouter>
      <AuthProvider>
        <Routes>
          <Route path="/connexion" element={<Connexion />} />
          <Route element={<Protege />}>
            <Route path="/" element={<Recherche />} />
            <Route path="/trajet/:id" element={<Detail />} />
            <Route path="/publier" element={<Publier />} />
            <Route path="/reservations" element={<Reservations />} />
            <Route path="/profil" element={<Profil />} />
          </Route>
        </Routes>
      </AuthProvider>
    </BrowserRouter>
  </React.StrictMode>,
)

if ('serviceWorker' in navigator && import.meta.env.PROD) {
  window.addEventListener('load', () => navigator.serviceWorker.register('/sw.js'))
}
