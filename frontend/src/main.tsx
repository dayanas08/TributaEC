import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import App from './App'
import LoginPreview from './aurora/LoginPreview'
import './index.css'

const root = document.getElementById('root')
if (!root) throw new Error('No se encontró el elemento raíz')
createRoot(root).render(
  <StrictMode>
    {new URLSearchParams(window.location.search).get('vista') === 'demo' ? <App /> : <LoginPreview />}
  </StrictMode>,
)
