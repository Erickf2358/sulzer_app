export interface TableStat {
  nombre: string
  filas: number
  columnas: number
}

export interface SnapshotStats {
  tablas: TableStat[]
  filas_invalidas: number
  labels: Record<string, number>
  fecha_exportacion: string
}

export interface SnapshotSummary {
  id: number
  creado: string
  archivo_labels: string
  archivo_xer: string
  fecha_exportacion: string
  proyecto: string
  stats: SnapshotStats
}

export interface KpiPar {
  dia: number | null
  acumulado: number | null
}

export interface PuntoCurva {
  fecha: string
  plan_dia: number | null
  real_dia: number | null
  plan_acum: number | null
}

export interface PesoZona {
  zona: string
  pct: number
}

export interface FilaResumen {
  nombre: string
  plan_dia: number | null
  plan_acum: number
  real_acum: number
  dif_acum: number
  fcst_dia: number | null
  fcst_acum: number | null
}

export interface FilaFrente {
  frente: string
  target_qty: number
  act_reg_cost: number
  target_cost: number
  remain_cost: number
}

export interface Hito {
  nombre: string
  fecha_inicio: string | null
  fecha_fin: string | null
}

export interface DashboardData {
  snapshot: {
    id: number
    creado: string
    proyecto: string
    fecha_exportacion: string
  }
  fechas: string[]
  fecha: string
  kpis: {
    cost_plan: KpiPar
    cost_actual: KpiPar
    pct_plan: KpiPar
    pct_actual: KpiPar
    pct_lookahead: KpiPar
  }
  curva: PuntoCurva[]
  peso: PesoZona[]
  zonas: FilaResumen[]
  ruta_critica: FilaResumen[]
  categorias: {
    desmantelamiento: FilaResumen[]
    lining: FilaResumen[]
    reparaciones: FilaResumen[]
  }
  frente: FilaFrente[]
  hitos: Hito[]
}

export async function fetchDashboard(fecha?: string): Promise<DashboardData> {
  const url = fecha ? `/api/dashboard/?date=${fecha}` : '/api/dashboard/'
  const res = await fetch(url)
  const body = await res.json()
  if (!res.ok) throw new Error(body.error ?? `HTTP ${res.status}`)
  return body
}

export async function fetchSnapshots(): Promise<SnapshotSummary[]> {
  const res = await fetch('/api/snapshots/')
  if (!res.ok) throw new Error(`HTTP ${res.status}`)
  return res.json()
}

export async function fetchLatestSnapshot(): Promise<SnapshotSummary | null> {
  const res = await fetch('/api/snapshots/latest/')
  if (res.status === 404) return null
  if (!res.ok) throw new Error(`HTTP ${res.status}`)
  return res.json()
}

export async function uploadSnapshot(
  labels: File,
  avances: File,
): Promise<SnapshotSummary> {
  const form = new FormData()
  form.append('labels', labels)
  form.append('avances', avances)
  const res = await fetch('/api/snapshots/', { method: 'POST', body: form })
  const body = await res.json()
  if (!res.ok) throw new Error(body.error ?? `HTTP ${res.status}`)
  return body
}
