import { useEffect, useState } from 'react'
import { PhaserOffice } from './game/PhaserOffice'
import { PreparedTaskCard } from './PreparedTaskCard'
import {
  defaultOfficeConfig, loadOfficeConfig, prepareTask, startWorkday,
  type Assignment, type OfficeConfig, type PreparedTask,
} from './orchestrator'

const milestones = [
  { label: 'OpenProject', status: 'Conectado', tone: 'ready' },
  { label: 'Oficina visual', status: 'En construcción', tone: 'active' },
  { label: 'Orquestador MCP', status: 'Pendiente', tone: 'waiting' },
] as const

function App() {
  const [workdayStarted, setWorkdayStarted] = useState(false)
  const [assignments, setAssignments] = useState<Assignment[]>([])
  const [workdayError, setWorkdayError] = useState<string | null>(null)
  const [loading, setLoading] = useState(false)
  const [preparedTasks, setPreparedTasks] = useState<PreparedTask[]>([])
  const [config, setConfig] = useState<OfficeConfig>(defaultOfficeConfig)

  useEffect(() => {
    void loadOfficeConfig().then(setConfig).catch(() => undefined)
  }, [])

  const handleStartWorkday = async () => {
    setLoading(true)
    setWorkdayError(null)
    try {
      const result = await startWorkday()
      setAssignments(result.active)
      const prepared = await Promise.all(result.active.map(({ work_package }) => prepareTask(work_package.id)))
      setPreparedTasks(prepared)
      setWorkdayStarted(true)
      window.dispatchEvent(new CustomEvent('arrels:start-workday', { detail: result }))
      result.active.forEach((assignment) => {
        window.dispatchEvent(new CustomEvent('arrels:worker-state', {
          detail: { worker: assignment.worker, state: 'working' },
        }))
      })
    } catch (error) {
      setWorkdayError(error instanceof Error ? error.message : 'No se pudo iniciar la jornada')
    } finally {
      setLoading(false)
    }
  }

  return (
    <main className="shell">
      <header className="topbar">
        <a className="brand" href="/" aria-label="Inicio de Arrels Pixel Office">
          <span className="brand__mark" aria-hidden="true">A</span>
          <span>
            <strong>{config.office_name}</strong>
            <small>{config.project} · {config.sprint}</small>
          </span>
        </a>
        <span className="environment">Entorno local</span>
      </header>

      <section className="hero" aria-labelledby="office-title">
        <div className="hero__copy">
          <p className="eyebrow">Centro de operaciones</p>
          <h1 id="office-title">La jornada empieza aquí.</h1>
          <p className="lede">
            Una oficina visual para coordinar tareas, trabajadores y revisiones de
            {config.project} sin perder el contexto del proyecto.
          </p>
          <button type="button" onClick={handleStartWorkday} disabled={workdayStarted || loading}>
            {loading ? 'Consultando…' : workdayStarted ? 'Jornada iniciada' : 'Iniciar jornada'}
            <span aria-hidden="true">→</span>
          </button>
          <p className="button-note" aria-live="polite">
            {workdayStarted
              ? 'La oficina está lista para recibir tareas.'
              : 'La consulta solo se ejecutará cuando pulses el botón.'}
          </p>
          {workdayError && <p className="error-message" role="alert">{workdayError}</p>}
        </div>

        <div className="office-placeholder">
          <PhaserOffice workers={config.workers} />
        </div>
      </section>

      <section className="tasks-panel" aria-labelledby="tasks-title">
        <div>
          <p className="eyebrow">Asignaciones</p>
          <h2 id="tasks-title">Trabajo activo</h2>
        </div>
        {assignments.length === 0 ? (
          <p className="empty-state">No hay tareas en curso asignadas a este lote.</p>
        ) : (
          <ul>
            {assignments.map(({ worker, work_package: task }) => (
              <li key={task.id}>
                <strong>{worker}</strong>
                <span>#{task.id} · {task.subject}</span>
                <small>{task.type_name} · {task.status_name}</small>
              </li>
            ))}
          </ul>
        )}
      </section>

      {preparedTasks.length > 0 && (
        <section className="preparation-panel" aria-labelledby="preparation-title">
          <div>
            <p className="eyebrow">Contexto</p>
            <h2 id="preparation-title">Trabajo preparado</h2>
          </div>
          <div className="prepared-list">
            {preparedTasks.map((task) => <PreparedTaskCard key={task.work_package_id} task={task} />)}
          </div>
        </section>
      )}

      <section className="status-panel" aria-labelledby="status-title">
        <div>
          <p className="eyebrow">Sistema</p>
          <h2 id="status-title">Estado de la oficina</h2>
        </div>
        <ul>
          {milestones.map((milestone) => (
            <li key={milestone.label}>
              <span className={`status-dot status-dot--${milestone.tone}`} aria-hidden="true" />
              <span>{milestone.label}</span>
              <strong>{milestone.status}</strong>
            </li>
          ))}
        </ul>
      </section>
    </main>
  )
}

export default App
