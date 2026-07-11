import { useEffect, useState } from 'react'
import type { SnapshotSummary } from '../api'
import { fetchLatestSnapshot, fetchSnapshots, uploadSnapshot } from '../api'
import { fmtFecha } from '../utils/format'

export default function UploadPage() {
  const [labelsFile, setLabelsFile] = useState<File | null>(null)
  const [avancesFile, setAvancesFile] = useState<File | null>(null)
  const [snapshot, setSnapshot] = useState<SnapshotSummary | null>(null)
  const [historial, setHistorial] = useState<SnapshotSummary[]>([])
  const [cargando, setCargando] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [mensaje, setMensaje] = useState<string | null>(null)

  useEffect(() => {
    fetchLatestSnapshot()
      .then(setSnapshot)
      .catch(() => setSnapshot(null))
    fetchSnapshots()
      .then(setHistorial)
      .catch(() => setHistorial([]))
  }, [])

  const onSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!labelsFile || !avancesFile) {
      setError('Seleccione ambos archivos antes de procesar.')
      return
    }
    setCargando(true)
    setError(null)
    setMensaje(null)
    try {
      const result = await uploadSnapshot(labelsFile, avancesFile)
      setSnapshot(result)
      setHistorial((prev) => [result, ...prev])
      setMensaje(`Carga #${result.id} procesada correctamente.`)
    } catch (err) {
      setError((err as Error).message)
    } finally {
      setCargando(false)
    }
  }

  return (
    <div className="space-y-6">
      <form onSubmit={onSubmit} className="rounded-lg bg-white p-6 shadow">
        <h2 className="mb-4 text-lg font-medium text-gray-700">
          Cargar archivos de avance
        </h2>
        <div className="grid gap-6 md:grid-cols-2">
          <label className="block">
            <span className="mb-1 block text-sm font-medium text-gray-600">
              Archivo de etiquetas (labels.xlsx)
            </span>
            <input
              type="file"
              accept=".xlsx"
              onChange={(e) => setLabelsFile(e.target.files?.[0] ?? null)}
              className="block w-full cursor-pointer rounded border border-gray-300 bg-gray-50 text-sm text-gray-700 file:mr-3 file:cursor-pointer file:border-0 file:bg-emerald-700 file:px-4 file:py-2 file:text-white"
            />
          </label>
          <label className="block">
            <span className="mb-1 block text-sm font-medium text-gray-600">
              Avance Primavera P6 (avances.txt / .xer)
            </span>
            <input
              type="file"
              accept=".txt,.xer"
              onChange={(e) => setAvancesFile(e.target.files?.[0] ?? null)}
              className="block w-full cursor-pointer rounded border border-gray-300 bg-gray-50 text-sm text-gray-700 file:mr-3 file:cursor-pointer file:border-0 file:bg-emerald-700 file:px-4 file:py-2 file:text-white"
            />
          </label>
        </div>
        <button
          type="submit"
          disabled={cargando}
          className="mt-6 rounded bg-blue-800 px-6 py-2 font-medium text-white hover:bg-blue-900 disabled:opacity-50"
        >
          {cargando ? 'Procesando…' : 'Procesar archivos'}
        </button>
        {mensaje && <p className="mt-3 text-sm text-green-700">{mensaje}</p>}
        {error && <p className="mt-3 text-sm text-red-700">{error}</p>}
      </form>

      {snapshot && (
        <div className="rounded-lg bg-white p-6 shadow">
          <h2 className="mb-1 text-lg font-medium text-gray-700">
            Última carga (#{snapshot.id})
          </h2>
          <p className="mb-4 text-sm text-gray-500">
            {snapshot.archivo_labels} + {snapshot.archivo_xer} — exportado el{' '}
            {snapshot.fecha_exportacion || 'N/D'} — filas inválidas:{' '}
            {snapshot.stats.filas_invalidas}
          </p>
          <div className="grid gap-6 md:grid-cols-2">
            <div>
              <h3 className="mb-2 text-sm font-semibold text-gray-600">
                Tablas del XER
              </h3>
              <table className="w-full text-sm">
                <thead>
                  <tr className="bg-blue-900 text-left text-white">
                    <th className="px-3 py-1.5">Tabla</th>
                    <th className="px-3 py-1.5 text-right">Filas</th>
                    <th className="px-3 py-1.5 text-right">Columnas</th>
                  </tr>
                </thead>
                <tbody>
                  {snapshot.stats.tablas.map((t) => (
                    <tr key={t.nombre} className="border-b border-gray-100">
                      <td className="px-3 py-1">{t.nombre}</td>
                      <td className="px-3 py-1 text-right">{t.filas}</td>
                      <td className="px-3 py-1 text-right">{t.columnas}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            <div>
              <h3 className="mb-2 text-sm font-semibold text-gray-600">
                Hojas de etiquetas
              </h3>
              <table className="w-full text-sm">
                <thead>
                  <tr className="bg-emerald-800 text-left text-white">
                    <th className="px-3 py-1.5">Hoja</th>
                    <th className="px-3 py-1.5 text-right">Filas</th>
                  </tr>
                </thead>
                <tbody>
                  {Object.entries(snapshot.stats.labels).map(([hoja, filas]) => (
                    <tr key={hoja} className="border-b border-gray-100">
                      <td className="px-3 py-1">{hoja}</td>
                      <td className="px-3 py-1 text-right">{filas}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      )}

      {historial.length > 0 && (
        <div className="rounded-lg bg-white p-6 shadow">
          <h2 className="mb-3 text-lg font-medium text-gray-700">
            Historial de cargas
          </h2>
          <table className="w-full text-sm">
            <thead>
              <tr className="bg-[#1F3864] text-left text-white">
                <th className="px-3 py-1.5">#</th>
                <th className="px-3 py-1.5">Fecha de carga</th>
                <th className="px-3 py-1.5">Archivos</th>
                <th className="px-3 py-1.5">Exportado</th>
                <th className="px-3 py-1.5 text-right">Excel</th>
              </tr>
            </thead>
            <tbody>
              {historial.map((s) => (
                <tr key={s.id} className="border-b border-gray-100">
                  <td className="px-3 py-1.5">{s.id}</td>
                  <td className="px-3 py-1.5">
                    {new Date(s.creado).toLocaleString('es-CO')}
                  </td>
                  <td className="px-3 py-1.5">
                    {s.archivo_labels} + {s.archivo_xer}
                  </td>
                  <td className="px-3 py-1.5">{fmtFecha(s.fecha_exportacion)}</td>
                  <td className="px-3 py-1.5 text-right">
                    <a
                      href={`/api/snapshots/${s.id}/excel/`}
                      className="rounded bg-emerald-700 px-3 py-1 text-xs font-medium text-white hover:bg-emerald-800"
                    >
                      Descargar
                    </a>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  )
}
