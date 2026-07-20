import axe from 'axe-core'
import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { vi } from 'vitest'
import App from './App'

vi.mock('./game/PhaserOffice', () => ({
  PhaserOffice: ({ workers }: { workers: string[] }) => <div aria-label="Oficina pixel">{workers.join(', ')}</div>,
}))

const config = {
  office_name: 'Demo Office', project: 'demo', sprint: 'Sprint X', active_status: 'En curso',
  supported_types: ['Task'], workers: ['ana', 'leo'],
}

const assignment = {
  worker: 'ana',
  work_package: {
    id: 17, subject: 'Crear portada', type_name: 'Task', status_name: 'En curso',
    sprint_name: 'Sprint X', href: '/api/v3/work_packages/17', lock_version: 1,
  },
}

function jsonResponse(body: unknown) {
  return Promise.resolve(new Response(JSON.stringify(body), {
    status: 200,
    headers: { 'Content-Type': 'application/json' },
  }))
}

function mockApi() {
  vi.spyOn(globalThis, 'fetch').mockImplementation((input) => {
    const url = String(input)
    if (url.endsWith('/api/config')) return jsonResponse(config)
    if (url.endsWith('/api/workday')) {
      return jsonResponse({ project: 'demo', sprint: 'Sprint X', queried: 1, queued: 1, assignments: [assignment], active: [assignment] })
    }
    if (url.includes('/prepare')) {
      return jsonResponse({
        work_package_id: 17, subject: 'Crear portada', description: '', comments: [], metadata: {},
        questions: ['¿Cuál es el objetivo observable de esta tarea?'], prompt: '# Prompt\nImplementa la portada.',
        attachments: [{ id: 9, name: 'ref.png', href: '/content', content_type: 'image/png', digest: 'unique' }],
      })
    }
    throw new Error(`Unexpected request: ${url}`)
  })
}

test('starts one workday, renders assignments and prepares a copyable prompt', async () => {
  mockApi()
  const user = userEvent.setup()
  const writeText = vi.spyOn(navigator.clipboard, 'writeText').mockResolvedValue(undefined)
  render(<App />)

  await waitFor(() => expect(screen.getByText('Demo Office')).toBeInTheDocument())
  await user.click(screen.getByRole('button', { name: 'Iniciar jornada' }))

  expect(await screen.findByText('#17 · Crear portada')).toBeInTheDocument()
  const question = await screen.findByLabelText('¿Cuál es el objetivo observable de esta tarea?')
  await user.type(question, 'Una portada responsive')
  expect(screen.getAllByAltText('ref.png')).toHaveLength(1)
  await user.click(screen.getByRole('button', { name: 'Copiar prompt' }))
  expect(writeText).toHaveBeenCalledWith(expect.stringContaining('Una portada responsive'))
  await user.click(screen.getByRole('button', { name: 'Marcar preparado' }))
  expect(screen.getByText('Preparado')).toBeInTheDocument()
})

test('has no automatic axe accessibility violations in the initial screen', async () => {
  mockApi()
  const { container } = render(<App />)
  await waitFor(() => expect(screen.getByText('Demo Office')).toBeInTheDocument())
  const result = await axe.run(container)
  expect(result.violations).toEqual([])
})
