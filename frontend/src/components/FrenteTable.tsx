import type { FilaFrente } from '../api'
import { fmtNum } from '../utils/format'

interface Props {
  filas: FilaFrente[]
}

export default function FrenteTable({ filas }: Props) {
  const total = filas.reduce(
    (acc, f) => ({
      target_qty: acc.target_qty + f.target_qty,
      act_reg_cost: acc.act_reg_cost + f.act_reg_cost,
      target_cost: acc.target_cost + f.target_cost,
      remain_cost: acc.remain_cost + f.remain_cost,
    }),
    { target_qty: 0, act_reg_cost: 0, target_cost: 0, remain_cost: 0 },
  )

  return (
    <div className="rounded-lg bg-white p-4 shadow">
      <h2 className="mb-2 text-sm font-semibold text-gray-700">Resumen por frente</h2>
      <div className="overflow-x-auto">
        <table className="w-full text-xs">
          <thead>
            <tr className="bg-[#1F3864] text-white">
              <th className="px-2 py-1.5 text-left font-medium">Frente</th>
              <th className="px-2 py-1.5 text-right font-medium">Cantidad plan</th>
              <th className="px-2 py-1.5 text-right font-medium">Costo real</th>
              <th className="px-2 py-1.5 text-right font-medium">Costo plan</th>
              <th className="px-2 py-1.5 text-right font-medium">Costo restante</th>
            </tr>
          </thead>
          <tbody>
            {filas.map((f) => (
              <tr key={f.frente} className="border-b border-gray-100">
                <td className="px-2 py-1 text-gray-700">{f.frente}</td>
                <td className="px-2 py-1 text-right">{fmtNum(f.target_qty, 0)}</td>
                <td className="px-2 py-1 text-right">{fmtNum(f.act_reg_cost)}</td>
                <td className="px-2 py-1 text-right">{fmtNum(f.target_cost)}</td>
                <td className="px-2 py-1 text-right">{fmtNum(f.remain_cost)}</td>
              </tr>
            ))}
            <tr className="border-t border-gray-300 font-semibold text-gray-800">
              <td className="px-2 py-1.5">Total</td>
              <td className="px-2 py-1.5 text-right">{fmtNum(total.target_qty, 0)}</td>
              <td className="px-2 py-1.5 text-right">{fmtNum(total.act_reg_cost)}</td>
              <td className="px-2 py-1.5 text-right">{fmtNum(total.target_cost)}</td>
              <td className="px-2 py-1.5 text-right">{fmtNum(total.remain_cost)}</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  )
}
