import { useState } from 'react'
import { AuroraButton, AuroraField, AuroraNotice } from './controls'
import './tokens.css'
import './login.css'

type Theme = 'light' | 'dark' | 'system'

export default function LoginPreview() {
  const [theme, setTheme] = useState<Theme>('system')
  const [showPassword, setShowPassword] = useState(false)
  const [notice, setNotice] = useState('')
  return <main className="aurora aurora-login" data-theme={theme}>
    <aside className="aurora-brand" aria-label="Presentación de TributaEC">
      <p className="aurora-brand-wordmark">tributaec.</p>
      <div className="aurora-brand-message">
        <p className="aurora-display">Tus comprobantes.<br />Todo más claro.</p>
        <p className="aurora-tagline">Un espacio tributario que pone el control en tus manos.</p>
      </div>
      <div className="aurora-glass">
        <p>TU ESPACIO TRIBUTARIO</p>
        <strong>$ 2.450,80</strong>
        <small>Información de ejemplo · Sin datos reales</small>
      </div>
      <p className="aurora-brand-footer">ECUADOR &nbsp; / &nbsp; TRIBUTAEC</p>
    </aside>
    <section className="aurora-login-pane" aria-labelledby="aurora-login-title">
      <div className="aurora-login-content">
        <p className="aurora-wordmark">tributaec.</p>
        <header className="aurora-login-heading">
          <h1 id="aurora-login-title">Bienvenido</h1>
          <p>Ingresa a tu espacio tributario.</p>
        </header>
        <div className="aurora-login-fields" aria-describedby="aurora-preview-disclaimer">
          <AuroraField label="Correo electrónico" type="email" value="usuario@ejemplo.com" readOnly autoComplete="off" />
          <AuroraField label="Contraseña" type={showPassword ? 'text' : 'password'} value="ejemplo123" readOnly autoComplete="off" />
          <AuroraButton variant="link" aria-pressed={showPassword} onClick={() => setShowPassword(value => !value)}>{showPassword ? 'Ocultar contraseña' : 'Mostrar contraseña'}</AuroraButton>
          <AuroraButton onClick={() => setNotice('El inicio de sesión todavía no está conectado. Esta acción no autentica ni crea sesiones.')}>Iniciar sesión</AuroraButton>
        </div>
        <AuroraButton variant="link" className="aurora-register" onClick={() => setNotice('El registro de cuentas se implementará en B01.1. No se ha creado ninguna cuenta.')}>¿No tienes cuenta? Regístrate</AuroraButton>
        <label className="aurora-theme">Tema
          <select value={theme} onChange={event => setTheme(event.target.value as Theme)}>
            <option value="light">Claro</option>
            <option value="dark">Oscuro</option>
            <option value="system">Sistema</option>
          </select>
        </label>
        {notice && <AuroraNotice>{notice}</AuroraNotice>}
      </div>
      <footer className="aurora-login-footer">
        <p id="aurora-preview-disclaimer">Prototipo · Datos ficticios. No ingreses credenciales reales.</p>
        <a href="/?vista=demo">Ver mesa de trabajo de demostración</a>
      </footer>
    </section>
  </main>
}
