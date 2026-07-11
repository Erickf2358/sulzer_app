import type { FilaResumen } from '../api'
import { fmtPct } from '../utils/format'

interface Props {
  titulo: string
  encabezado: string
  filas: FilaResumen[]
}

const CELDA_PLAN = 'bg-[#E2EFDA]'
const CELDA_FCST = 'bg-[#DDEBF7]'

export default function ResumenTable({ titulo, encabezado, filas }: Props) {
  if (filas.length === 0) return null
  return (
    <div className="rounded-lg bg-white p-4 shadow">
      <h2 className="mb-2 text-sm font-semibold text-gray-700">{titulo}</h2>
      <div className="overflow-x-auto">
        <table className="w-full text-xs">
          <thead>
            <tr className="bg-[#1F3864] text-white">
              <th className="px-2 py-1.5 text-left font-medium">{encabezado}</th>
              <th className="px-2 py-1.5 text-right font-medium">% Plan día</th>
              <th className="px-2 py-1.5 text-right font-medium">% Plan acum.</th>
              <th className="px-2 py-1.5 text-right font-medium">% Real acum.</th>
              <th className="px-2 py-1.5 text-right font-medium">Dif. acum.</th>
              <th className="px-2 py-1.5 text-right font-medium">% Fcst día</th>
              <th className="px-2 py-1.5 text-right font-medium">% Fcst acum.</th>
            </tr>
          </thead>
          <tbody>
            {filas.map((f) => (
              <tr key={f.nombre} className="border-b border-gray-100">
                <td className="px-2 py-1 text-gray-700">{f.nombre}</td>
                <td className={`px-2 py-1 text-right ${CELDA_PLAN}`}>{fmtPct(f.plan_dia)}</td>
                <td className={`px-2 py-1 text-right ${CELDA_PLAN}`}>{fmtPct(f.plan_acum)}</td>
                <td className="px-2 py-1 text-right">{fmtPct(f.real_acum)}</td>
                <td
                  className={`px-2 py-1 text-right ${
                    f.dif_acum < 0 ? 'text-red-700' : 'text-gray-700'
                  }`}
                >
                  {fmtPct(f.dif_acum)}
                </td>
                <td className={`px-2 py-1 text-right ${CELDA_FCST}`}>{fmtPct(f.fcst_dia)}</td>
                <td className={`px-2 py-1 text-right ${CELDA_FCST}`}>{fmtPct(f.fcst_acum)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}
