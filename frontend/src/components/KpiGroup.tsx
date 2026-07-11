interface KpiItem {
  valor: string
  sub: string
}

interface Props {
  titulo: string
  variante: 'verde' | 'azul' | 'ocre'
  items: KpiItem[]
}

const FONDOS: Record<Props['variante'], string> = {
  verde: 'bg-[#C6E0B4] text-[#3B5E28]',
  azul: 'bg-[#BDD7EE] text-[#1F3864]',
  ocre: 'bg-[#E3D5A8] text-[#7A5C00]',
}

export default function KpiGroup({ titulo, variante, items }: Props) {
  return (
    <div className="overflow-hidden rounded-lg bg-white shadow">
      <div className={`px-3 py-1.5 text-center text-sm font-semibold ${FONDOS[variante]}`}>
        {titulo}
      </div>
      <div className="grid grid-cols-2 divide-x divide-gray-100">
        {items.map((item) => (
          <div key={item.sub} className="px-3 py-3 text-center">
            <div className="text-xl font-semibold text-gray-800">{item.valor}</div>
            <div className="mt-0.5 text-xs text-gray-500">{item.sub}</div>
          </div>
        ))}
      </div>
    </div>
  )
}
