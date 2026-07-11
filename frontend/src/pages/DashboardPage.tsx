import { useEffect, useState } from 'react'
import type { DashboardData } from '../api'
import { fetchDashboard } from '../api'
import CurvaChart from '../components/CurvaChart'
import FrenteTable from '../components/FrenteTable'
import HitosTable from '../components/HitosTable'
import KpiGroup from '../components/KpiGroup'
import PesoBar from '../components/PesoBar'
import ResumenTable from '../components/ResumenTable'
import { fmtFechaLarga, fmtNum, fmtPct } from '../utils/format'

export default function DashboardPage() {
  const [data, setData] = useState<DashboardData | null>(null)
  const [fecha, setFecha] = useState<string | undefined>()
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    fetchDashboard(fecha)
      .then((d) => {
        setData(d)
        setError(null)
      })
      .catch((err: Error) => setError(err.message))
  }, [fecha])

  if (error) {
    return (
      <div className="rounded-lg bg-white p-6 shadow">
        <p className="text-gray-600">{error}</p>
        <p className="mt-2 text-sm text-gray-400">
          Cargue los archivos en la pestaña «Cargar datos» para ver el dashboard.
        </p>
      </div>
    )
  }

  if (!data) {
    return (
      <div className="rounded-lg bg-white p-6 shadow">
        <p className="text-gray-500">Cargando dashboard…</p>
      </div>
    )
  }

  const { kpis } = data

  return (
    <div className="space-y-4">
      {/* Barra de fecha */}
      <div className="flex flex-wrap items-center justify-between gap-3 rounded-lg bg-white px-4 py-3 shadow">
        <p className="text-sm text-gray-500">
          Proyecto {data.snapshot.proyecto} — exportado el {data.snapshot.fecha_exportacion}
          {' '}(carga #{data.snapshot.id})
        </p>
        <label className="flex items-center gap-2 text-sm text-gray-600">
          Fecha
          <select
            value={data.fecha}
            onChange={(e) => setFecha(e.target.value)}
            className="rounded border border-gray-300 bg-white px-3 py-1.5 text-sm"
          >
            {data.fechas.map((f) => (
              <option key={f} value={f}>
                {fmtFechaLarga(f)}
              </option>
            ))}
          </select>
        </label>
      </div>

      {/* Tarjetas KPI */}
      <div className="grid grid-cols-1 gap-3 sm:grid-cols-2 xl:grid-cols-5">
        <KpiGroup
          titulo="Costo Plan"
          variante="verde"
          items={[
            { valor: fmtNum(kpis.cost_plan.dia), sub: 'Del día' },
            { valor: fmtNum(kpis.cost_plan.acumulado), sub: 'Acumulado' },
          ]}
        />
        <KpiGroup
          titulo="Costo Real"
          variante="azul"
          items={[
            { valor: fmtNum(kpis.cost_actual.dia), sub: 'Del día' },
            { valor: fmtNum(kpis.cost_actual.acumulado), sub: 'Acumulado' },
          ]}
        />
        <KpiGroup
          titulo="% Plan"
          variante="verde"
          items={[
            { valor: fmtPct(kpis.pct_plan.dia), sub: 'Del día' },
            { valor: fmtPct(kpis.pct_plan.acumulado), sub: 'Acumulado' },
          ]}
        />
        <KpiGroup
          titulo="% Real"
          variante="azul"
          items={[
            { valor: fmtPct(kpis.pct_actual.dia), sub: 'Del día' },
            { valor: fmtPct(kpis.pct_actual.acumulado), sub: 'Acumulado' },
          ]}
        />
        <KpiGroup
          titulo="% Proyección 24 h"
          variante="ocre"
          items={[
            { valor: fmtPct(kpis.pct_lookahead.dia), sub: 'Del día' },
            { valor: fmtPct(kpis.pct_lookahead.acumulado), sub: 'Acumulado' },
          ]}
        />
      </div>

      {/* Gráfico principal */}
      <CurvaChart datos={data.curva} fechaSeleccionada={data.fecha} />

      {/* Peso % por zona */}
      <PesoBar datos={data.peso} />

      {/* Tablas de resumen */}
      <ResumenTable titulo="Resumen por zonas" encabezado="Zona" filas={data.zonas} />
      <ResumenTable
        titulo="Resumen por ruta crítica"
        encabezado="WBS"
        filas={data.ruta_critica}
      />
      <ResumenTable
        titulo="Resumen desmantelamiento"
        encabezado="WBS"
        filas={data.categorias.desmantelamiento}
      />
      <ResumenTable
        titulo="Resumen lining"
        encabezado="WBS"
        filas={data.categorias.lining}
      />
      <ResumenTable
        titulo="Resumen reparaciones"
        encabezado="WBS"
        filas={data.categorias.reparaciones}
      />

      {/* Frente e hitos */}
      <div className="grid grid-cols-1 gap-4 xl:grid-cols-2">
        <FrenteTable filas={data.frente} />
        <HitosTable hitos={data.hitos} />
      </div>
    </div>
  )
}
