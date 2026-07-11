import {
  Bar,
  CartesianGrid,
  ComposedChart,
  Legend,
  Line,
  ReferenceLine,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'
import type { PuntoCurva } from '../api'
import { COLORES } from '../utils/colores'
import { fmtFechaCorta, fmtFechaLarga, fmtNum } from '../utils/format'

interface Props {
  datos: PuntoCurva[]
  fechaSeleccionada: string
}

export default function CurvaChart({ datos, fechaSeleccionada }: Props) {
  return (
    <div className="rounded-lg bg-white p-4 shadow">
      <h2 className="mb-2 text-center text-sm font-semibold text-gray-600">
        Costo diario vs. plan acumulado
      </h2>
      <ResponsiveContainer width="100%" height={320}>
        <ComposedChart data={datos} margin={{ top: 8, right: 8, left: 0, bottom: 0 }}>
          <CartesianGrid stroke="#EEE" vertical={false} />
          <XAxis
            dataKey="fecha"
            tickFormatter={fmtFechaCorta}
            tick={{ fontSize: 11, fill: '#6B7280' }}
            tickMargin={6}
          />
          <YAxis
            yAxisId="dia"
            tick={{ fontSize: 11, fill: '#6B7280' }}
            width={50}
          />
          <YAxis
            yAxisId="acum"
            orientation="right"
            tick={{ fontSize: 11, fill: '#6B7280' }}
            width={55}
            tickFormatter={(v: number) => fmtNum(v, 0)}
          />
          <Tooltip
            formatter={(value) => fmtNum(value as number)}
            labelFormatter={(label) => fmtFechaLarga(label as string)}
          />
          <Legend wrapperStyle={{ fontSize: 12 }} />
          <ReferenceLine
            yAxisId="dia"
            x={fechaSeleccionada}
            stroke="#9CA3AF"
            strokeDasharray="4 4"
          />
          <Bar
            yAxisId="dia"
            dataKey="plan_dia"
            name="Costo plan (día)"
            fill={COLORES.planVerde}
            radius={[3, 3, 0, 0]}
          />
          <Bar
            yAxisId="dia"
            dataKey="real_dia"
            name="Costo real (día)"
            fill={COLORES.realAzul}
            radius={[3, 3, 0, 0]}
          />
          <Line
            yAxisId="acum"
            dataKey="plan_acum"
            name="Plan acumulado"
            stroke={COLORES.ocre}
            strokeWidth={2}
            dot={false}
          />
        </ComposedChart>
      </ResponsiveContainer>
    </div>
  )
}
