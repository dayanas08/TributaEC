import { useState } from 'react'
import { Icon } from '../components/Icon'
import { AuroraButton, AuroraField, AuroraNotice } from './controls'
import './tokens.css'
import './login.css'

type Theme = 'light' | 'dark' | 'system'

function Wordmark() {
  return <div className="aurora-logo">
    <span className="aurora-logo-mark"><Icon name="layers" className="size-7" /></span>
    <span>tributa<span className="aurora-logo-accent">ec.</span><small>ESTUDIO TRIBUTARIO DIGITAL</small></span>
  </div>
}

export default function LoginPreview() {
  const [theme, setTheme] = useState<Theme>('system')
  const [showPassword, setShowPassword] = useState(false)
  const [notice, setNotice] = useState('')
  return <main className="aurora aurora-login" data-theme={theme}>
    <aside className="aurora-brand" aria-label="Presentación de TributaEC">
      <Wordmark />
      <div className="aurora-brand-message">
        <p className="aurora-eyebrow">GESTIÓN TRIBUTARIA DIGITAL</p>
        <p className="aurora-display">Más claridad.<br />Mayor control.</p>
        <p className="aurora-tagline">Toda tu información, en un solo lugar.</p>
        <div className="aurora-capabilities">
          <p className="aurora-eyebrow">TU ESPACIO DE TRABAJO</p>
          <ul>{['Organización documental', 'Gestión de contribuyentes', 'Reportes tributarios'].map(item => <li key={item}><span><Icon name="check" className="size-4" /></span>{item}</li>)}</ul>
          <small>Alcance previsto del sistema.</small>
        </div>
      </div>
      <p className="aurora-brand-footer">ECUADOR · TRIBUTAEC</p>
    </aside>
    <section className="aurora-login-pane" aria-labelledby="aurora-login-title">
      <div className="aurora-login-content">
        <div className="aurora-login-top"><Wordmark />
          <label className="aurora-theme"><span>Tema</span>
            <select value={theme} onChange={event => setTheme(event.target.value as Theme)}>
              <option value="light">Claro</option>
              <option value="dark">Oscuro</option>
              <option value="system">Sistema</option>
            </select>
          </label>
        </div>
        <header className="aurora-login-heading">
          <h1 id="aurora-login-title">Bienvenido de nuevo.</h1>
          <p>Ingresa a tu espacio de trabajo.</p>
        </header>
        <div className="aurora-login-fields" aria-describedby="aurora-preview-disclaimer">
          <AuroraField label="Correo electrónico" type="email" value="usuario@ejemplo.com" readOnly autoComplete="off" />
          <AuroraField label="Contraseña" type={showPassword ? 'text' : 'password'} value="ejemplo123" readOnly autoComplete="off" />
          <AuroraButton variant="link" className="aurora-password-toggle" aria-pressed={showPassword} onClick={() => setShowPassword(value => !value)}>{showPassword ? 'Ocultar contraseña' : 'Mostrar contraseña'}</AuroraButton>
          <AuroraButton onClick={() => setNotice('El acceso real todavía no está disponible.')}>Iniciar sesión</AuroraButton>
        </div>
        <AuroraButton variant="link" className="aurora-register" onClick={() => setNotice('El registro de cuentas todavía no está disponible.')}>¿No tienes cuenta? <strong>Regístrate</strong></AuroraButton>
        <div className="aurora-feedback"><AuroraNotice>{notice}</AuroraNotice></div>
        <footer className="aurora-login-footer">
          <p id="aurora-preview-disclaimer">Vista previa · Sin autenticación activa. Datos ficticios.</p>
          <a href="/?vista=demo">Explorar demostración</a>
        </footer>
      </div>
    </section>
  </main>
}
