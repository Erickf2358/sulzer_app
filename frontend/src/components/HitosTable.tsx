import type { Hito } from '../api'
import { fmtFecha } from '../utils/format'

interface Props {
  hitos: Hito[]
}

export default function HitosTable({ hitos }: Props) {
  return (
    <div className="rounded-lg bg-white p-4 shadow">
      <h2 className="mb-2 text-sm font-semibold text-gray-700">Hitos de entrega</h2>
      <div className="overflow-x-auto">
        <table className="w-full text-xs">
          <thead>
            <tr className="bg-[#1F3864] text-white">
              <th className="px-2 py-1.5 text-left font-medium">Hito</th>
              <th className="px-2 py-1.5 text-right font-medium">Fecha inicio</th>
              <th className="px-2 py-1.5 text-right font-medium">Fecha fin</th>
            </tr>
          </thead>
          <tbody>
            {hitos.map((h) => (
              <tr key={h.nombre} className="border-b border-gray-100">
                <td className="px-2 py-1 text-gray-700">{h.nombre}</td>
                <td className="px-2 py-1 text-right">{fmtFecha(h.fecha_inicio)}</td>
                <td className="px-2 py-1 text-right">{fmtFecha(h.fecha_fin)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}
