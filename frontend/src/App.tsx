import { useState } from 'react'
import DashboardPage from './pages/DashboardPage'
import UploadPage from './pages/UploadPage'

type Pestana = 'dashboard' | 'cargar'

const PESTANAS: { id: Pestana; nombre: string }[] = [
  { id: 'dashboard', nombre: 'Dashboard' },
  { id: 'cargar', nombre: 'Cargar datos' },
]

function App() {
  const [pestana, setPestana] = useState<Pestana>('dashboard')

  return (
    <div className="min-h-screen">
      <header className="bg-white shadow-sm">
        <div className="mx-auto max-w-7xl px-6 pt-4">
          <h1 className="text-2xl font-semibold text-gray-800">
            TRABAJOS INTERNOS PARA Actualización Tecnológica SULZER
          </h1>
          <p className="text-sm text-gray-500">Plan vs Real — T2003</p>
          <nav className="mt-3 flex gap-1">
            {PESTANAS.map((p) => (
              <button
                key={p.id}
                onClick={() => setPestana(p.id)}
                className={`rounded-t px-4 py-2 text-sm font-medium ${
                  pestana === p.id
                    ? 'border-b-2 border-blue-800 bg-gray-50 text-blue-900'
                    : 'text-gray-500 hover:text-gray-800'
                }`}
              >
                {p.nombre}
              </button>
            ))}
          </nav>
        </div>
      </header>

      <main className="mx-auto max-w-7xl px-6 py-8">
        {pestana === 'dashboard' ? <DashboardPage /> : <UploadPage />}
      </main>
    </div>
  )
}

export default App
