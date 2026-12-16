import { useEffect, useState } from 'react'
import { checkBackendHealth } from './services/api'

type BackendStatus = 'connecting' | 'connected' | 'disconnected'

function App() {
  const [status, setStatus] =
    useState<BackendStatus>('connecting')

  useEffect(() => {
    checkBackendHealth()
      .then((data) => {
        setStatus(
          data.status === 'healthy'
            ? 'connected'
            : 'disconnected'
        )
      })
      .catch(() => {
        setStatus('disconnected')
      })
  }, [])

  return (
    <main className="min-h-screen bg-slate-950 text-white flex items-center justify-center px-6">

      <div className="text-center">

        <div className="mb-6 text-sm text-emerald-400">
          LLM Cost Optimization Platform
        </div>

        <h1 className="text-5xl font-bold tracking-tight">
          CostLens AI
        </h1>

        <p className="mt-4 text-lg text-slate-400">
          Spend Less on AI. Without Guesswork.
        </p>

        <div
          role="status"
          className="mt-8 inline-flex items-center gap-2 rounded-full border border-slate-700 px-4 py-2"
        >
          <span
            className={`h-3 w-3 rounded-full ${
              status === 'connected'
                ? 'bg-emerald-500'
                : status === 'connecting'
                  ? 'bg-yellow-500'
                  : 'bg-red-500'
            }`}
          />

          <span className="text-sm">
            Backend: {status}
          </span>
        </div>

        <p className="mt-6 text-sm text-slate-500">
          Development environment verification
        </p>

      </div>

    </main>
  )
}

export default App