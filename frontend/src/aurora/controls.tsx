import { useId } from 'react'
import type { ButtonHTMLAttributes, InputHTMLAttributes, ReactNode } from 'react'

export function AuroraButton({ variant = 'primary', className = '', type = 'button', ...props }: ButtonHTMLAttributes<HTMLButtonElement> & { variant?: 'primary' | 'secondary' | 'link' }) {
  return <button {...props} type={type} className={`aurora-button aurora-button--${variant} ${className}`} />
}

export function AuroraField({ label, error, id, ...props }: InputHTMLAttributes<HTMLInputElement> & { label: string; error?: string }) {
  const generatedId = useId()
  const inputId = id ?? generatedId
  const describedBy = [props['aria-describedby'], error ? inputId + '-error' : undefined].filter(Boolean).join(' ') || undefined
  return <div className="aurora-field-group">
    <label className="aurora-field" htmlFor={inputId} data-invalid={Boolean(error)}>
      <span>{label}</span>
      <input {...props} id={inputId} aria-invalid={error ? true : props['aria-invalid']} aria-describedby={describedBy} />
    </label>
    {error && <p className="aurora-field-error" id={inputId + '-error'}>{error}</p>}
  </div>
}

export function AuroraNotice({ children }: { children: ReactNode }) {
  return <p className="aurora-notice" role="status">{children}</p>
}
