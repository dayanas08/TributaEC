import { useState } from 'react'
import { Icon } from './components/Icon'
import type { IconName } from './components/Icon'

type Section = 'inicio' | 'contribuyentes' | 'documentos' | 'reportes'

const sections: { id: Section; label: string; icon: IconName; description: string }[] = [
  { id: 'inicio', label: 'Inicio', icon: 'home', description: 'Vista general del entorno de demostración.' },
  { id: 'contribuyentes', label: 'Contribuyentes', icon: 'users', description: 'Gestión de perfiles tributarios y accesos autorizados.' },
  { id: 'documentos', label: 'Comprobantes', icon: 'file', description: 'Registro y consulta de facturas, retenciones y notas de crédito.' },
  { id: 'reportes', label: 'Reportes', icon: 'chart', description: 'Consultas y exportaciones por contribuyente y período.' },
]

const stats = [
  { label: 'Comprobantes', value: '0', note: 'Sin documentos cargados', icon: 'file' },
  { label: 'Contribuyentes', value: '0', note: 'Sin perfiles registrados', icon: 'users' },
  { label: 'Reportes', value: '0', note: 'Sin reportes generados', icon: 'chart' },
] satisfies { label: string; value: string; note: string; icon: IconName }[]

export default function App() {
  const [section, setSection] = useState<Section>('inicio')
  const current = sections.find((item) => item.id === section)!
  return (
    <div className="min-h-screen lg:grid lg:grid-cols-[240px_minmax(0,1fr)]">
      <a href="#contenido" className="sr-only focus:not-sr-only focus:absolute focus:z-50 focus:bg-white focus:p-3">Saltar al contenido</a>
      <aside className="bg-ink px-5 py-6 text-white lg:flex lg:min-h-screen lg:flex-col">
        <div className="flex items-center gap-3">
          <span className="grid size-10 place-items-center rounded-xl bg-[#b7ecd7] text-ink"><Icon name="layers" className="size-6" /></span>
          <div><p className="text-xl font-bold tracking-tight">TributaEC<span className="text-[#b7ecd7]">.</span></p><p className="text-xs text-white/70">Gestión tributaria</p></div>
        </div>
        <nav aria-label="Navegación principal" className="mt-7 grid grid-cols-2 gap-2 sm:grid-cols-4 lg:grid-cols-1">
          {sections.map((item) => (
            <button key={item.id} type="button" aria-current={section === item.id ? 'page' : undefined} onClick={() => setSection(item.id)}
              className={`flex items-center gap-2 rounded-lg px-3 py-3 text-left text-sm font-medium transition-colors focus-visible:outline-white ${section === item.id ? 'bg-white/15 text-white' : 'text-white/75 hover:bg-white/10 hover:text-white'}`}>
              <Icon name={item.icon} />{item.label}
            </button>
          ))}
        </nav>
        <div className="mt-8 border-t border-white/15 pt-5 lg:mt-auto">
          <p className="flex items-center gap-2 text-sm font-semibold"><Icon name="shield" /> Entorno local</p>
          <p className="mt-2 text-xs leading-relaxed text-white/70">Sin conexión a servicios tributarios externos.</p>
        </div>
      </aside>
      <main id="contenido" className="min-w-0">
        <header className="flex flex-wrap items-center justify-between gap-3 border-b border-[#dce4df] bg-white px-5 py-4 sm:px-9">
          <p className="text-sm font-medium text-muted">Espacio de trabajo <span aria-hidden="true">/</span> <span className="text-ink">{current.label}</span></p>
          <span className="rounded-full border border-[#c5dfd3] bg-[#e9f5ef] px-3 py-1 text-xs font-semibold text-[#185a47]">Modo demostración</span>
        </header>
        <div className="mx-auto max-w-[1200px] px-5 py-8 sm:px-9 lg:py-12">
          {section === 'inicio' ? (
            <>
              <section className="rounded-2xl bg-ink p-7 text-white sm:p-10">
                <p className="text-xs font-bold uppercase tracking-[0.19em] text-[#b7ecd7]">Tu gestión, en orden</p>
                <h1 className="mt-4 max-w-2xl text-3xl font-semibold tracking-tight sm:text-5xl">Controla tus comprobantes en un solo lugar.</h1>
                <p className="mt-4 max-w-xl text-sm leading-relaxed text-white/80 sm:text-base">Una base para organizar documentos tributarios, consultar información y preparar reportes de forma centralizada.</p>
                <button type="button" onClick={() => setSection('documentos')} className="mt-7 inline-flex items-center gap-2 rounded-lg bg-[#b7ecd7] px-4 py-3 text-sm font-bold text-ink hover:bg-white focus-visible:outline-white">Explorar comprobantes <Icon name="arrow" /></button>
              </section>
              <section aria-labelledby="resumen" className="mt-8">
                <h2 id="resumen" className="text-xl font-semibold tracking-tight">Resumen general</h2>
                <p className="mt-1 text-sm text-muted">Estado inicial de la demostración; no representa datos de una empresa.</p>
                <div className="mt-4 grid gap-4 sm:grid-cols-3">
                  {stats.map((stat) => <article key={stat.label} className="rounded-xl border border-[#dce4df] bg-white p-5"><div className="flex items-center justify-between gap-2"><h3 className="text-sm font-medium text-muted">{stat.label}</h3><span className="rounded-lg bg-[#e9f5ef] p-2 text-accent"><Icon name={stat.icon} /></span></div><p className="mt-4 text-4xl font-semibold tracking-tight">{stat.value}</p><p className="mt-2 text-xs text-muted">{stat.note}</p></article>)}
                </div>
              </section>
              <section aria-labelledby="modulos" className="mt-8">
                <h2 id="modulos" className="text-xl font-semibold">Módulos del sistema</h2>
                <div className="mt-4 divide-y divide-[#dce4df] rounded-xl border border-[#dce4df] bg-white">
                  {sections.filter((item) => item.id !== 'inicio').map((item) => <button type="button" key={item.id} onClick={() => setSection(item.id)} className="flex w-full items-center gap-4 p-5 text-left hover:bg-[#f0f6f2]"><span className="rounded-lg bg-paper p-3 text-accent"><Icon name={item.icon} /></span><span className="min-w-0 flex-1"><span className="block font-semibold">{item.label}</span><span className="mt-1 block text-sm text-muted">{item.description}</span></span><Icon name="arrow" /></button>)}
                </div>
              </section>
            </>
          ) : (
            <section className="rounded-2xl border border-[#dce4df] bg-white p-8">
              <span className="inline-flex rounded-xl bg-[#e9f5ef] p-3 text-accent"><Icon name={current.icon} className="size-7" /></span>
              <h1 className="mt-4 text-3xl font-semibold">{current.label}</h1>
              <p className="mt-3 max-w-lg text-muted">{current.description}</p>
              <p className="mt-6 rounded-lg bg-paper p-4 text-sm text-muted">Módulo planificado. Las operaciones reales estarán disponibles cuando se implemente el backend correspondiente.</p>
              <button type="button" onClick={() => setSection('inicio')} className="mt-6 rounded-lg bg-ink px-4 py-3 text-sm font-semibold text-white hover:bg-accent">Volver al inicio</button>
            </section>
          )}
          <footer className="mt-10 border-t border-[#dce4df] pt-5 text-xs text-muted">TributaEC · Sprint 0 · Prototipo de interfaz sin datos reales</footer>
        </div>
      </main>
    </div>
  )
}
