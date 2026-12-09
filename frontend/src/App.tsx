import { useState } from 'react'
import { Icon } from './components/Icon'
import type { IconName } from './components/Icon'

type Section = 'inicio' | 'documentos' | 'contribuyentes' | 'reportes'
type Status = 'Por revisar' | 'Organizado' | 'Observación'
type Document = { id: string; name: string; type: string; day: string; period: string; amount: number; status: Status; note: string }
const periods = [{ id: '2026-12', label: 'Diciembre 2026' }, { id: '2026-11', label: 'Noviembre 2026' }]
const demo: Document[] = [
  { id: 'DEMO-001', name: 'Papelería de ejemplo', type: 'Factura recibida', day: '08 dic', period: '2026-12', amount: 84.5, status: 'Por revisar', note: 'Comprueba el concepto antes de asignar una categoría.' },
  { id: 'DEMO-002', name: 'Servicios de ejemplo', type: 'Retención emitida', day: '07 dic', period: '2026-12', amount: 12.8, status: 'Organizado', note: 'Registro ficticio marcado como organizado.' },
  { id: 'DEMO-003', name: 'Comercial de ejemplo', type: 'Nota de crédito recibida', day: '06 dic', period: '2026-12', amount: 35, status: 'Observación', note: 'Verifica la referencia al comprobante original.' },
  { id: 'DEMO-004', name: 'Taller de ejemplo', type: 'Factura emitida', day: '04 dic', period: '2026-12', amount: 210, status: 'Organizado', note: 'Registro ficticio marcado como organizado.' },
  { id: 'DEMO-005', name: 'Estudio de ejemplo', type: 'Factura recibida', day: '02 dic', period: '2026-12', amount: 62, status: 'Por revisar', note: 'Comprueba si corresponde al contribuyente seleccionado.' },
  { id: 'DEMO-006', name: 'Proveedor de ejemplo', type: 'Factura recibida', day: '23 nov', period: '2026-11', amount: 48, status: 'Organizado', note: 'Registro ficticio del período anterior.' },
  { id: 'DEMO-007', name: 'Oficina de ejemplo', type: 'Factura emitida', day: '19 nov', period: '2026-11', amount: 175, status: 'Organizado', note: 'Registro ficticio del período anterior.' },
]
const navigation: { id: Section; label: string; icon: IconName }[] = [
  { id: 'inicio', label: 'Mesa de trabajo', icon: 'home' },
  { id: 'documentos', label: 'Comprobantes', icon: 'file' },
  { id: 'contribuyentes', label: 'Contribuyentes', icon: 'users' },
  { id: 'reportes', label: 'Reportes', icon: 'chart' },
]
const money = new Intl.NumberFormat('es-EC', { style: 'currency', currency: 'USD' })
const tone = (s: Status) => s === 'Organizado' ? 'good' : s === 'Observación' ? 'warn' : 'pending'

export default function App() {
  const [section, setSection] = useState<Section>('inicio')
  const [period, setPeriod] = useState(periods[0].id)
  const [showDemo, setShowDemo] = useState(true)
  const [filter, setFilter] = useState('Todos')
  const [query, setQuery] = useState('')
  const [selected, setSelected] = useState<string | null>(null)
  const records = showDemo ? demo.filter(d => d.period === period) : []
  const organized = records.filter(d => d.status === 'Organizado').length
  const pending = records.filter(d => d.status === 'Por revisar').length
  const observations = records.filter(d => d.status === 'Observación').length
  const progress = records.length ? Math.round(100 * organized / records.length) : 0
  const periodLabel = periods.find(p => p.id === period)?.label ?? ''
  const visible = records.filter(d => (filter === 'Todos' || d.status === filter) && [d.id, d.name, d.type].join(' ').toLowerCase().includes(query.toLowerCase().trim()))
  const detail = visible.find(d => d.id === selected)
  function navigate(next: Section, status = 'Todos') {
    setSection(next); setFilter(status); setQuery(''); setSelected(null)
  }

  function documentList(compact = false) {
    const items = compact ? records.filter(d => d.status !== 'Organizado').slice(0, 3) : visible
    return <div className="document-list">
      {items.length === 0 ? <div className="empty-state"><Icon name="file" /><strong>{records.length ? 'Sin coincidencias' : 'Todavía no hay comprobantes'}</strong><p>{records.length ? 'Prueba otro filtro o búsqueda.' : 'Activa los datos ficticios para explorar el flujo de revisión.'}</p></div> : items.map(d => <button type="button" key={d.id} className="document-row" onClick={() => { if (compact) navigate('documentos'); setSelected(d.id) }} aria-pressed={selected === d.id}>
        <span className="document-icon"><Icon name="file" /></span><span className="document-description"><strong>{d.name}</strong><small>{d.type} · {d.day} · {d.id}</small></span><span className="document-meta"><span className={'status '+tone(d.status)}>{d.status}</span><strong>{money.format(d.amount)}</strong></span><Icon name="arrow" className="size-4 shrink-0" />
      </button>)}
    </div>
  }

  return <div className="workspace">
    <a href="#contenido" className="skip-link">Saltar al contenido</a>
    <aside className="sidebar">
      <div className="brand"><span className="brand-mark"><Icon name="layers" className="size-7" /></span><div><strong>tributa<span>ec.</span></strong><small>ESTUDIO TRIBUTARIO DIGITAL</small></div></div>
      <div className="workspace-label"><span className="avatar">DE</span><div><strong>Espacio de ejemplo</strong><small>Contribuyente ficticio</small></div></div>
      <p className="nav-label">ESPACIO DE TRABAJO</p>
      <nav aria-label="Navegación principal">{navigation.map(n => <button type="button" key={n.id} aria-current={section === n.id ? 'page' : undefined} className={section === n.id ? 'nav-item active' : 'nav-item'} onClick={() => navigate(n.id)}><Icon name={n.icon} />{n.label}</button>)}</nav>
      <div className="sidebar-bottom"><Icon name="shield" /><strong>Tu información, bajo control.</strong><p>Prototipo local. Sin conexión al SRI ni a servicios externos.</p></div>
    </aside>
    <main id="contenido">
      <header className="topbar"><div><span className="overline">TRIBUTAEC / {navigation.find(n => n.id === section)?.label}</span></div><div className="top-controls"><label className="period-control"><span>Período</span><select value={period} onChange={e => { setPeriod(e.target.value); setSelected(null) }}>{periods.map(p => <option key={p.id} value={p.id}>{p.label}</option>)}</select></label><button type="button" className="demo-toggle" aria-pressed={showDemo} onClick={() => { setShowDemo(!showDemo); setSelected(null) }}><span className={showDemo ? 'switch on' : 'switch'} /> Datos demo</button></div></header>
      <div className="content">
        <div className="demo-notice" role="status"><span className="demo-dot" />{showDemo ? 'Demostración con registros completamente ficticios. No son comprobantes tributarios válidos.' : 'Modo vacío: no se muestran registros ficticios ni información real.'}</div>
        {section === 'inicio' ? <>
          <div className="intro"><div><p className="overline">TU MESA DE TRABAJO · {periodLabel}</p><h1>Todo en orden.<br /><em>Un paso a la vez.</em></h1><p>Organiza, revisa y entiende tus comprobantes sin perder el contexto de tu período.</p></div><button type="button" className="primary" onClick={() => navigate('documentos', pending ? 'Por revisar' : 'Todos')}>Abrir bandeja <Icon name="arrow" /></button></div>
          <div className="dashboard-grid">
            <section className="progress-card" aria-labelledby="progress-title"><div className="progress-heading"><div><p className="overline">01 / ORGANIZACIÓN</p><h2 id="progress-title">Tu período, de un vistazo</h2></div><span className="soft-tag">Indicador interno</span></div><div className="progress-main"><div className="ring" style={{ background: 'conic-gradient(#bdebd7 '+progress+'%, #ffffff24 0)' }}><div><strong>{progress}%</strong><small>organizado</small></div></div><div><p className="progress-number">{organized}<span> / {records.length}</span></p><p>Comprobantes organizados</p><small>No mide cumplimiento fiscal ni declaraciones presentadas.</small></div></div><div className="progress-footer"><span><span className="legend-dot mint" />{organized} organizados</span><span><span className="legend-dot lilac" />{pending} por revisar</span><span><span className="legend-dot peach" />{observations} observaciones</span></div></section>
            <section className="next-card"><p className="overline">02 / TU SIGUIENTE PASO</p><span className="next-index">{pending + observations}</span><h2>{pending + observations ? 'Documentos que requieren atención' : 'No hay pendientes visibles'}</h2><p>{pending + observations ? 'Empieza por los pendientes y revisa las observaciones antes de preparar un resumen.' : 'Explora tus documentos o activa los ejemplos para probar el recorrido.'}</p><button type="button" className="text-button" onClick={() => navigate('documentos', pending ? 'Por revisar' : observations ? 'Observación' : 'Todos')}>Revisar bandeja <Icon name="arrow" className="size-4" /></button></section>
            <section className="panel inbox"><div className="panel-title"><div><p className="overline">03 / BANDEJA</p><h2>Prioridades de revisión</h2></div><button type="button" className="text-button" onClick={() => navigate('documentos')}>Ver todos <Icon name="arrow" className="size-4" /></button></div>{documentList(true)}</section>
            <section className="panel workflow"><p className="overline">04 / RECORRIDO</p><h2>De documento a reporte</h2><p>Una ruta clara para tu período.</p><div className="steps">{[{title:'Organiza',desc:'Encuentra tus comprobantes.', target:'documentos'},{title:'Revisa',desc:'Identifica pendientes y observaciones.',target:'documentos'},{title:'Comprende',desc:'Consulta el resumen del período.',target:'reportes'}].map((s,i) => <button type="button" key={s.title} onClick={() => navigate(s.target as Section, i === 1 ? 'Por revisar' : 'Todos')}><span>{String(i+1).padStart(2,'0')}</span><div><strong>{s.title}</strong><small>{s.desc}</small></div><Icon name="arrow" className="size-4" /></button>)}</div></section>
          </div>
        </> : section === 'documentos' ? <>
          <div className="intro"><div><p className="overline">BANDEJA · {periodLabel}</p><h1>Comprobantes.</h1><p>Busca, filtra y consulta sin abandonar tu contexto.</p></div></div>
          <div className="panel"><div className="filters"><label>Buscar comprobantes<input value={query} onChange={e => {setQuery(e.target.value);setSelected(null)}} placeholder="Nombre, tipo o código" /></label><label>Estado<select value={filter} onChange={e => {setFilter(e.target.value);setSelected(null)}}>{['Todos','Por revisar','Organizado','Observación'].map(s => <option key={s}>{s}</option>)}</select></label></div><p className="result-count" aria-live="polite">{visible.length} de {records.length} registros ficticios</p><div className={detail ? 'detail-layout' : ''}>{documentList()}{detail && <aside className="detail" aria-label="Detalle de comprobante"><div className="panel-title"><span className={'status '+tone(detail.status)}>{detail.status}</span><button type="button" className="text-button" onClick={() => setSelected(null)}>Cerrar ×</button></div><h2>{detail.name}</h2><p>{detail.id} · {detail.type}</p><strong className="detail-amount">{money.format(detail.amount)}</strong><dl><dt>Fecha de ejemplo</dt><dd>{detail.day}</dd><dt>Período</dt><dd>{periodLabel}</dd><dt>Origen</dt><dd>Datos sintéticos locales</dd></dl><div className="detail-note"><strong>Nota de revisión</strong><p>{detail.note}</p></div></aside>}</div></div>
        </> : section === 'reportes' ? <>
          <div className="intro"><div><p className="overline">RESUMEN · {periodLabel}</p><h1>Entiende tu período.</h1><p>Indicadores demostrativos de organización, no cálculos tributarios oficiales.</p></div></div>
          <div className="panel report-panel"><h2>Distribución por estado</h2>{([{label:'Organizado',count:organized,tone:'good'},{label:'Por revisar',count:pending,tone:'pending'},{label:'Observación',count:observations,tone:'warn'}]).map(s => <div className="report-line" key={s.label}><div><strong>{s.label}</strong><span>{s.count}</span></div><div className="bar-track"><div className={'bar '+s.tone} style={{width: (records.length ? s.count/records.length*100 : 0)+'%'}} /></div></div>)}<p className="muted">Las exportaciones y el cálculo de reportes reales se implementarán posteriormente.</p><button type="button" className="primary" onClick={() => navigate('documentos')}>Consultar registros <Icon name="arrow" /></button></div>
        </> : <>
          <div className="intro"><div><p className="overline">ESPACIOS DE TRABAJO</p><h1>Contribuyentes.</h1><p>Una futura vista para gestionar ámbitos y accesos autorizados.</p></div></div>
          <div className="panel empty-state"><Icon name="users" /><h2>{showDemo ? 'Contribuyente de ejemplo' : 'Sin contribuyentes registrados'}</h2><p>El acceso por contribuyente se implementará con autenticación y autorización en el servidor. Este prototipo no crea cuentas ni almacena datos.</p><button type="button" className="primary" onClick={() => navigate('inicio')}>Volver a la mesa de trabajo <Icon name="arrow" /></button></div>
        </>}
        <footer>TributaEC · Prototipo Sprint 0 · Ecuador · Sin conexión externa</footer>
      </div>
    </main>
  </div>
}
