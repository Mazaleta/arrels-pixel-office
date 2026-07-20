import { useMemo, useState } from 'react'
import { attachmentUrl, type PreparedTask } from './orchestrator'

type Props = {
  task: PreparedTask
}

export function PreparedTaskCard({ task }: Props) {
  const [answers, setAnswers] = useState<Record<number, string>>({})
  const [copied, setCopied] = useState(false)
  const [marked, setMarked] = useState(false)

  const completedPrompt = useMemo(() => {
    const answered = task.questions
      .map((question, index) => ({ question, answer: answers[index]?.trim() }))
      .filter((item) => item.answer)
    if (answered.length === 0) return task.prompt
    return `${task.prompt}\n## Respuestas de Maria\n${answered
      .map((item) => `- ${item.question}\n  ${item.answer}`)
      .join('\n')}\n`
  }, [answers, task.prompt, task.questions])

  const copyPrompt = async () => {
    await navigator.clipboard.writeText(completedPrompt)
    setCopied(true)
  }

  return (
    <article className={`prepared-task ${marked ? 'prepared-task--marked' : ''}`}>
      <header>
        <div>
          <small>#{task.work_package_id}</small>
          <h3>{task.subject}</h3>
        </div>
        {marked && <span className="ready-badge">Preparado</span>}
      </header>

      {task.questions.length > 0 && (
        <section className="questions" aria-labelledby={`questions-${task.work_package_id}`}>
          <h4 id={`questions-${task.work_package_id}`}>Información necesaria</h4>
          {task.questions.map((question, index) => (
            <label key={question}>
              <span>{question}</span>
              <textarea
                value={answers[index] ?? ''}
                onChange={(event) => setAnswers((current) => ({ ...current, [index]: event.target.value }))}
                rows={2}
              />
            </label>
          ))}
        </section>
      )}

      {task.attachments.length > 0 && (
        <section className="attachments" aria-label="Adjuntos de la tarea">
          {task.attachments.map((attachment) => (
            <figure key={attachment.digest}>
              {attachment.content_type.startsWith('image/') ? (
                <img src={attachmentUrl(attachment.id)} alt={attachment.name} loading="lazy" />
              ) : (
                <a href={attachmentUrl(attachment.id)} target="_blank" rel="noreferrer">Abrir archivo</a>
              )}
              <figcaption>{attachment.name}</figcaption>
            </figure>
          ))}
        </section>
      )}

      <details className="prompt-block">
        <summary>Ver prompt preparado</summary>
        <pre>{completedPrompt}</pre>
      </details>
      <footer>
        <button type="button" className="secondary-button" onClick={copyPrompt}>
          {copied ? 'Copiado' : 'Copiar prompt'}
        </button>
        <button type="button" onClick={() => setMarked((value) => !value)}>
          {marked ? 'Quitar marca' : 'Marcar preparado'}
        </button>
      </footer>
    </article>
  )
}
