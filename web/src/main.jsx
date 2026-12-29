import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom'
import Shell from './components/Shell.jsx'
import Discover from './pages/Discover.jsx'
import Home from './pages/Home.jsx'
import Login from './pages/Login.jsx'
import Search from './pages/Search.jsx'
import Session from './pages/Session.jsx'
import './styles.css'

createRoot(document.getElementById('root')).render(
  <StrictMode>
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Login />} />
        <Route path="/u/:user/:sesi" element={<Shell />}>
          <Route index element={<Home />} />
          <Route path="discover" element={<Discover />} />
          <Route path="sesi/:id" element={<Session />} />
          <Route path="cari" element={<Search />} />
        </Route>
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </BrowserRouter>
  </StrictMode>,
)
