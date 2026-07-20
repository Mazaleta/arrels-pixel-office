export type WorkPackage = {
  id: number
  subject: string
  type_name: string
  status_name: string
  sprint_name: string | null
  href: string
}

export type Assignment = {
  worker: string
  work_package: WorkPackage
}

export type WorkdayResult = {
  project: string
  sprint: string
  queried: number
  queued: number
  assignments: Assignment[]
  active: Assignment[]
}

export type Attachment = {
  id: number
  name: string
  href: string
  content_type: string
  digest: string
}

export type PreparedTask = {
  work_package_id: number
  subject: string
  description: string
  comments: string[]
  attachments: Attachment[]
  metadata: Record<string, unknown>
  questions: string[]
  prompt: string
}

export type OfficeConfig = {
  office_name: string
  project: string
  sprint: string
  active_status: string
  supported_types: string[]
  workers: string[]
}

export const defaultOfficeConfig: OfficeConfig = {
  office_name: 'Pixel Office',
  project: 'project',
  sprint: 'Sprint',
  active_status: 'En curso',
  supported_types: ['Task', 'Feature', 'Bug'],
  workers: ['worker-1', 'worker-2'],
}

export async function startWorkday(): Promise<WorkdayResult> {
  const response = await fetch('/orchestrator/api/workday', { method: 'POST' })
  const body = await response.json() as WorkdayResult | { error: string }
  if (!response.ok || 'error' in body) {
    throw new Error('error' in body ? body.error : `Error ${response.status}`)
  }
  return body
}

export async function prepareTask(workPackageId: number): Promise<PreparedTask> {
  const response = await fetch(`/orchestrator/api/tasks/${workPackageId}/prepare`, { method: 'POST' })
  const body = await response.json() as PreparedTask | { error: string }
  if (!response.ok || 'error' in body) {
    throw new Error('error' in body ? body.error : `Error ${response.status}`)
  }
  return body
}

export function attachmentUrl(attachmentId: number): string {
  return `/orchestrator/api/attachments/${attachmentId}/content`
}

export async function loadOfficeConfig(): Promise<OfficeConfig> {
  const response = await fetch('/orchestrator/api/config')
  const body = await response.json() as OfficeConfig | { error: string }
  if (!response.ok || 'error' in body) {
    throw new Error('error' in body ? body.error : `Error ${response.status}`)
  }
  return body
}
