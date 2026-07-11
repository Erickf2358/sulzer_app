const LOCALE = 'es-CO'

export function fmtNum(v: number | null | undefined, dec = 2): string {
  if (v == null) return '—'
  return v.toLocaleString(LOCALE, {
    minimumFractionDigits: dec,
    maximumFractionDigits: dec,
  })
}

export function fmtEntero(v: number | null | undefined): string {
  return fmtNum(v, 0)
}

export function fmtMoneda(v: number | null | undefined): string {
  if (v == null) return '—'
  return '$' + fmtNum(v, 0)
}

export function fmtPct(v: number | null | undefined, dec = 2): string {
  if (v == null) return '—'
  return (v * 100).toLocaleString(LOCALE, {
    minimumFractionDigits: dec,
    maximumFractionDigits: dec,
  }) + '%'
}

/** '2026-07-20' -> 'lunes, 20 de julio de 2026' */
export function fmtFechaLarga(iso: string): string {
  return new Date(iso + 'T00:00:00').toLocaleDateString(LOCALE, {
    weekday: 'long',
    day: 'numeric',
    month: 'long',
    year: 'numeric',
  })
}

/** '2026-07-20' -> '20 jul' */
export function fmtFechaCorta(iso: string): string {
  return new Date(iso + 'T00:00:00').toLocaleDateString(LOCALE, {
    day: '2-digit',
    month: 'short',
  })
}

/** '2026-07-20' -> '20/07/2026' */
export function fmtFecha(iso: string | null): string {
  if (!iso) return '—'
  return new Date(iso + 'T00:00:00').toLocaleDateString(LOCALE, {
    day: '2-digit',
    month: '2-digit',
    year: 'numeric',
  })
}
