import { useEffect, useRef, useState } from 'react'
import {
  ArrowRight,
  ArrowLeft,
  Plus,
  Trash2,
  Sparkles,
  SquarePen,
  CircleHelp,
  X,
  FileText,
  Check,
  ChartNoAxesColumnIncreasing,
  Moon,
  Sun,
} from 'lucide-react'
import {
  getCatalog,
  extract,
  optimize,
  numbers,
  tasks,
  qualities,
} from './costlensApi'
import type { Raw, Model, Report, Field, Review } from './costlensApi'
import './costlens.css'
import Results from './Results'
import './dashboard.css'

const sample =
  'Our support team uses OpenAI GPT-6.2 Sol to classify 100,000 tickets per month. Each request averages 2,000 input and 500 output tokens. A repeated prefix accounts for 60% of the input. We can batch 20% of requests. Balanced quality is fine.'
const numeric = Object.keys(numbers) as (keyof typeof numbers)[]
const blank = (): Review => ({ workload: {}, issues: [], missing_fields: [] })
function payload({ workload: w }: Review): Raw {
  const out: Raw = {
    name: String(w.name ?? '').trim(),
    provider: w.provider,
    model_id: w.model_id,
    task_type: w.task_type,
    quality_requirement: w.quality_requirement,
  }
  for (const key of numeric)
    out[key] = w[key] == null || w[key] === '' ? null : Number(w[key])
  return out
}

function Editor({
  item,
  models,
  update,
}: {
  item: Review
  models: Model[]
  update: (v: Review) => void
}) {
  const w = item.workload
  function set(key: Field, value: string) {
    const changed = key === 'provider' ? ['provider', 'model_id'] : [key]
    const next = {
      ...w,
      [key]: value,
      inferred_fields: w.inferred_fields?.filter((k) => !changed.includes(k)),
    }
    if (key === 'provider') next.model_id = ''
    update({
      workload: next,
      issues: item.issues.filter((i) => !changed.includes(i.field)),
      missing_fields: item.missing_fields.filter((k) => !changed.includes(k)),
    })
  }
  function label(key: Field, title: string) {
    return (
      <span>
        {title} {w.inferred_fields?.includes(key) && <em>AI inferred</em>}{' '}
        {item.missing_fields.includes(key) && <em>Missing</em>}
      </span>
    )
  }
  function select(key: Field, title: string, choices: Record<string, string>) {
    const value = String(w[key] ?? '')
    return (
      <label>
        {label(key, title)}
        <select
          required
          value={Object.hasOwn(choices, value) ? value : ''}
          onChange={(e) => set(key, e.target.value)}
        >
          <option value="">Select…</option>
          {Object.entries(choices).map(([v, name]) => (
            <option key={v} value={v}>
              {name}
            </option>
          ))}
        </select>
      </label>
    )
  }
  return (
    <>
      {item.issues.map((i) => (
        <p role="alert" key={i.field + i.message}>
          {i.message}
        </p>
      ))}
      <div className="fields">
        <label>
          {label('name', 'Workload name')}
          <input
            required
            maxLength={100}
            pattern=".*\S.*"
            value={w.name ?? ''}
            onChange={(e) => set('name', e.target.value)}
            placeholder="e.g. Ticket triage"
          />
        </label>
        {select(
          'provider',
          'Provider',
          Object.fromEntries(models.map((m) => [m.provider, m.provider])),
        )}
        {select(
          'model_id',
          'Model',
          Object.fromEntries(
            models
              .filter((m) => m.provider === w.provider)
              .map((m) => [m.id, m.name]),
          ),
        )}
        {numeric.slice(0, 3).map(numberField)}
        {select('task_type', 'Task', tasks)}
        {select('quality_requirement', 'Quality', qualities)}
        {numeric.slice(3).map(numberField)}
      </div>
    </>
  )
  function numberField(key: keyof typeof numbers) {
    const [title, min, max] = numbers[key]
    return (
      <label key={key}>
        {label(key, title)}
        <input
          required
          type="number"
          step={key.endsWith('percentage') ? 'any' : 1}
          min={min}
          max={max}
          value={w[key] ?? ''}
          onChange={(e) => set(key, e.target.value)}
        />
      </label>
    )
  }
}
const draftKey = 'costlens:workload-draft:v1'
function readDraft(): { text: string; rows: Review[] } {
  try {
    const data = JSON.parse(sessionStorage.getItem(draftKey) || 'null')
    if (
      typeof data?.text === 'string' &&
      Array.isArray(data.rows) &&
      data.rows.every(
        (row: Review) =>
          row?.workload &&
          Array.isArray(row.issues) &&
          Array.isArray(row.missing_fields) &&
          (!row.workload.inferred_fields ||
            Array.isArray(row.workload.inferred_fields)),
      )
    ) {
      return data
    }
  } catch {
    // A blocked or unreadable draft must not prevent manual entry.
  }
  return { text: '', rows: [] }
}

export default function CostLens() {
  const [page, show] = useState<'start' | 'edit' | 'report'>('start')
  const [draft] = useState(readDraft)
  const [text, write] = useState(draft.text)
  const [rows, save] = useState<Review[]>(draft.rows)
  const [models, catalog] = useState<Model[]>([])
  const [busy, wait] = useState(false)
  const [notice, tell] = useState('')
  const [result, report] = useState<Report>()
  const [dark, theme] = useState(() => {
    try {
      return localStorage.getItem('cl-theme') === 'dark'
    } catch {
      return false
    }
  })
  const help = useRef<HTMLDialogElement>(null)
  useEffect(() => {
    document.title = 'CostLens AI | AI cost calculator'
  }, [])
  useEffect(() => {
    try {
      if (text || rows.length)
        sessionStorage.setItem(draftKey, JSON.stringify({ text, rows }))
      else sessionStorage.removeItem(draftKey)
    } catch {
      // Keep editing available without browser storage.
    }
  }, [text, rows])

  async function resumeDraft() {
    wait(true)
    tell('')
    try {
      if (!models.length) catalog(await getCatalog())
      show('edit')
      window.scrollTo(0, 0)
    } catch {
      tell(
        'Cannot load the model catalog. Your draft is still here. Try again.',
      )
    } finally {
      wait(false)
    }
  }

  async function review(ai: boolean) {
    wait(true)
    tell('')
    try {
      if (!models.length) catalog(await getCatalog())
      if (ai) {
        try {
          const data = await extract(text.trim())
          save(data.workloads.length ? data.workloads : [blank()])
          tell(data.ready_for_calculation ? '' : data.message)
        } catch {
          save([blank()])
          tell('AI extraction is unavailable. Enter your workload manually.')
        }
      } else save([blank()])
      show('edit')
      window.scrollTo(0, 0)
    } catch {
      tell(
        'Could not load models. Your draft is still here. Check your connection and try again.',
      )
    } finally {
      wait(false)
    }
  }
  async function run() {
    wait(true)
    tell('')
    try {
      report(await optimize(rows.map(payload)))
      show('report')
      window.scrollTo(0, 0)
    } catch (e) {
      tell(
        e instanceof Error && !(e instanceof TypeError)
          ? e.message
          : 'Could not reach the optimizer. Your entries are still here.',
      )
    } finally {
      wait(false)
    }
  }
  return (
    <div className={dark ? 'cl night' : 'cl'}>
      <header>
        <nav>
          <div className="logo">
            <span>
              <ChartNoAxesColumnIncreasing size={22} strokeWidth={3} />
            </span>
            CostLens <b>AI</b>
          </div>
          <div className="actions">
            <button
              aria-label="Toggle dark theme"
              aria-pressed={dark}
              onClick={() => {
                theme(!dark)
                try {
                  localStorage.setItem('cl-theme', dark ? 'light' : 'dark')
                } catch {
                  /* Session only. */
                }
              }}
            >
              {dark ? <Sun size={19} /> : <Moon size={19} />}
            </button>
            <button onClick={() => help.current?.showModal()}>
              <CircleHelp size={17} />
              How it works
            </button>
          </div>
        </nav>
      </header>
      <dialog ref={help}>
        <button aria-label="Close" onClick={() => help.current?.close()}>
          <X />
        </button>
        <h2>How it works</h2>
        <ol>
          <li>
            Describe your workloads or enter them manually. AI extraction sends
            your description to Gemini.
          </li>
          <li>
            Check the model, monthly volume, average tokens per request and
            eligible percentages. Use 0 if a discount does not apply.
          </li>
          <li>
            Confirm to compare costs. Each workload is evaluated separately
            using catalog prices and estimated quality tiers.
          </li>
        </ol>
      </dialog>
      <main className={page === 'report' ? 'reportPage' : ''}>
        {page === 'start' ? (
          <>
            <div className="hero">
              <div>
                <h1>
                  Find the savings in
                  <br />
                  your <span>AI spend.</span>
                </h1>
                <p>
                  Compare model costs, caching and batch pricing
                  <br className="wide" /> using your own workload.
                </p>
              </div>
              <div className="art" aria-hidden="true">
                {[1, 2, 3, 4].map((n) => (
                  <div key={n}>
                    <i />
                  </div>
                ))}
              </div>
            </div>
            <section className="sheet entry">
              <div className="tabs">
                <strong>
                  <Sparkles size={17} />
                  Describe with AI
                </strong>
                <button disabled={busy} onClick={() => review(false)}>
                  <SquarePen size={16} />
                  Enter manually
                </button>
              </div>
              <label htmlFor="desc">How do you use AI?</label>
              <textarea
                id="desc"
                placeholder="e.g. We use GPT-6.2 Sol for support tickets, with 100,000 requests a month and about 2,000 input tokens per request…"
                value={text}
                disabled={busy}
                maxLength={6000}
                onChange={(e) => write(e.target.value)}
              />
              <div className="row">
                <button
                  className="example"
                  disabled={busy}
                  onClick={() => write(sample)}
                >
                  <FileText size={16} />
                  Use an example
                </button>
                <small>{text.length.toLocaleString('en-US')} / 6,000</small>
              </div>
              <div className="row action">
                <small>
                  Sent to Gemini. Leave out API keys and customer data.
                </small>
                <button
                  className="primary"
                  disabled={busy || text.trim().length < 10}
                  onClick={() => review(true)}
                >
                  {busy ? 'Preparing…' : 'Review workloads'}
                  <ArrowRight size={17} />
                </button>
              </div>
              {text.length > 0 && text.trim().length < 10 && (
                <p>Enter at least 10 characters.</p>
              )}
            </section>
            {busy && !models.length && (
              <p role="status">Loading models… The server may take a minute to start.</p>
            )}
            {(text || rows.length > 0) && (
              <div>
                {rows.length > 0 && (
                  <button type="button" disabled={busy} onClick={resumeDraft}>
                    Resume previous entries <ArrowRight size={16} />
                  </button>
                )}
                <button
                  type="button"
                  disabled={busy}
                  onClick={() => {
                    if (
                      !window.confirm(
                        'Clear the description and all workload entries in this tab?',
                      )
                    )
                      return
                    write('')
                    save([])
                    report(undefined)
                    tell('')
                  }}
                >
                  Clear draft
                </button>
                <p>
                  Drafts use this tab’s session storage when available. Clear
                  your draft on shared devices.
                </p>
              </div>
            )}
          </>
        ) : (
          <>
            <button
              disabled={busy}
              onClick={() => {
                show(page === 'edit' ? 'start' : 'edit')
                tell('')
                window.scrollTo(0, 0)
              }}
            >
              <ArrowLeft size={17} />
              {page === 'edit' ? 'Back to description' : 'Edit workloads'}
            </button>
            <h1 className="title">
              {page === 'edit' ? 'Review workloads' : 'Your cost comparison'}
            </h1>
            {page === 'edit' ? (
              <form
                onSubmit={(e) => {
                  e.preventDefault()
                  void run()
                }}
              >
                <p>
                  Check AI-inferred values. Fill any blanks before confirming.
                  Use 0% when a discount does not apply.
                </p>
                {notice && (
                  <p className="notice" role="status">
                    {notice}
                  </p>
                )}
                <fieldset disabled={busy}>
                  {rows.map((item, i) => (
                    <section className="sheet" key={i}>
                      <div className="row">
                        <h2>Workload {i + 1}</h2>
                        {rows.length > 1 && (
                          <button
                            type="button"
                            aria-label={'Remove workload ' + (i + 1)}
                            onClick={() => save(rows.filter((_, j) => i !== j))}
                          >
                            <Trash2 size={18} />
                          </button>
                        )}
                      </div>
                      <Editor
                        models={models}
                        item={item}
                        update={(v) =>
                          save(rows.map((old, j) => (j === i ? v : old)))
                        }
                      />
                    </section>
                  ))}
                  <div className="row">
                    <button
                      type="button"
                      disabled={rows.length >= 50}
                      onClick={() => save([...rows, blank()])}
                    >
                      <Plus size={18} />
                      Add workload
                    </button>
                    <button className="primary" type="submit">
                      <Check size={18} />
                      {busy ? 'Comparing…' : 'Confirm & compare'}
                    </button>
                  </div>
                </fieldset>
              </form>
            ) : (
              result && (
                <Results report={result} workloads={rows.map(payload)} />
              )
            )}
          </>
        )}
        {page === 'start' && notice && (
          <p className="notice" role="status">
            {notice}
          </p>
        )}
      </main>
    </div>
  )
}
