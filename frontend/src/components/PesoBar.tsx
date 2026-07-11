import type { PesoZona } from '../api'
import { colorDeZona } from '../utils/colores'
import { fmtPct } from '../utils/format'

interface Props {
  datos: PesoZona[]
}

export default function PesoBar({ datos }: Props) {
  return (
    <div className="rounded-lg bg-white p-4 shadow">
      <h2 className="mb-3 text-center text-sm font-semibold text-gray-600">
        Peso % por zona (cantidad objetivo)
      </h2>
      <div className="flex flex-col gap-4 md:flex-row md:items-center">
        <ul className="shrink-0 space-y-1 text-xs text-gray-600">
          {datos.map((z) => (
            <li key={z.zona} className="flex items-center gap-2">
              <span
                className="inline-block h-2.5 w-2.5 rounded-full"
                style={{ backgroundColor: colorDeZona(z.zona) }}
              />
              {z.zona}
            </li>
          ))}
        </ul>
        <div className="flex h-9 w-full overflow-hidden rounded">
          {datos.map((z) => (
            <div
              key={z.zona}
              className="flex items-center justify-center border-r-2 border-white text-xs font-semibold text-white last:border-r-0"
              style={{
                width: `${z.pct * 100}%`,
                backgroundColor: colorDeZona(z.zona),
              }}
              title={`${z.zona}: ${fmtPct(z.pct)}`}
            >
              {z.pct >= 0.05 ? fmtPct(z.pct, 0) : ''}
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}
