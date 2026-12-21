import { useState, useRef } from 'react'
import {
  ArrowUpRight,
  Download,
  Mail,
  Link2,
  ChevronDown,
  Copy,
  X,
} from 'lucide-react'
import { publish } from './costlensApi'
import type { Raw, Report, Saved } from './costlensApi'

const money = (v: number | string) =>
  Number(v).toLocaleString('en-US', { style: 'currency', currency: 'USD' })
const levers = [
  ['model_switch_savings', 'Model switch', '#69dab0'],
  ['cache_savings', 'Caching', '#86bafa'],
  ['batch_savings', 'Batching', '#ffcb79'],
  ['routing_savings', 'Routing', '#c8a5f9'],
] as const
const status = {
  disabled: 'Email is disabled. Use the saved link below.',
  accepted: 'Email accepted by the delivery provider.',
  rejected: 'Email was rejected. Your saved link is available below.',
  unconfirmed: 'Email status unknown. Use the saved link below.',
  not_requested: 'Your public report is ready.',
}
type Mode = 'link' | 'report' | 'call' | 'alerts'
const captions = {
  link: 'Create public link',
  report: 'Email my report',
  call: 'Request a Meterline call',
  alerts: 'Sign up for price alerts',
}

export default function Results({
  report: r,
  workloads,
}: {
  report: Report
  workloads: Raw[]
}) {
  const [annual, year] = useState(false)
  const [active, select] = useState(-1)
  const [mode, choose] = useState<Mode>('link')
  const [busy, wait] = useState(false)
  const [error, tell] = useState('')
  const [saved, setSaved] = useState<Saved>()
  const [copied, copy] = useState(false)
  const modal = useRef<HTMLDialogElement>(null)
  const scale = annual ? 12 : 1
  const unit = annual ? 'yr' : 'mo'
  const amount = Number(r.total_monthly_savings)
  const rows = active < 0 ? r.workloads : [r.workloads[active]]
  const segments = levers.map(([key, label, color]) => ({
    label,
    color,
    value: rows.reduce((a, w) => a + Number(w.recommended_option[key]), 0),
  }))
  const total = segments.reduce((s, x) => s + Math.max(0, x.value), 0)
  function open(next: Mode) {
    if (next !== 'link') setSaved(undefined)
    choose(next)
    tell('')
    copy(false)
    modal.current?.showModal()
  }
  async function submit(form: HTMLFormElement) {
    const data = new FormData(form)
    wait(true)
    tell('')
    try {
      const lead =
        mode === 'link'
          ? undefined
          : {
              intent: mode,
              email: String(data.get('email')).trim(),
              company: String(data.get('company') || ''),
              role: String(data.get('role') || ''),
              spend: String(data.get('spend') || ''),
            }
      setSaved(await publish(workloads, lead))
      form.reset()
    } catch (e) {
      tell(
        e instanceof Error && e.message.includes('limit reached')
          ? e.message
          : 'Could not save. Check your email and backend connection.',
      )
    } finally {
      wait(false)
    }
  }
  const high = amount > 1000
  const low = amount < 50
  return (
    <>
      <div className="tools">
        <div className="period">
          {['Monthly', 'Annual'].map((label, i) => (
            <button
              key={label}
              aria-pressed={Boolean(i) === annual}
              onClick={() => year(Boolean(i))}
            >
              {label}
            </button>
          ))}
        </div>
        <div className="actions">
          <button onClick={() => window.print()}>
            <Download size={16} />
            Print / PDF
          </button>
          <button onClick={() => open('link')}>
            <Link2 size={17} />
            Share
          </button>
          <button className="primary" onClick={() => open('report')}>
            <Mail size={17} />
            Email report
          </button>
        </div>
      </div>
      <div className="metrics">
        <div>
          <small>Current / {unit}</small>
          <strong>
            {money(Number(r.total_baseline_monthly_cost) * scale)}
          </strong>
        </div>
        <div>
          <small>Optimized / {unit}</small>
          <strong>
            {money(Number(r.total_optimized_monthly_cost) * scale)}
          </strong>
        </div>
        <div>
          <small>Estimated annual savings</small>
          <strong>{money(r.total_annual_savings)}</strong>
        </div>
      </div>
      <section className="insight">
        <div>
          <small>Estimated {annual ? 'annual' : 'monthly'} savings</small>
          <strong>{money(amount * scale)}</strong>
          <span>
            {r.savings_percentage}% reduction across {workloads.length} workload
            {workloads.length === 1 ? '' : 's'}
          </span>
          <div className="tracks">
            {[
              ['Current', r.total_baseline_monthly_cost],
              ['Optimized', r.total_optimized_monthly_cost],
            ].map(([k, v]) => (
              <div key={k}>
                {k}
                <div>
                  <i
                    style={{
                      width:
                        (100 * Number(v)) /
                          (Number(r.total_baseline_monthly_cost) || 1) +
                        '%',
                    }}
                  />
                </div>
              </div>
            ))}
          </div>
        </div>
        <div>
          <label>
            Where savings come from
            <select
              aria-label="Savings by workload"
              value={active}
              onChange={(e) => select(Number(e.target.value))}
            >
              <option value={-1}>All workloads</option>
              {r.workloads.map((w, i) => (
                <option key={i} value={i}>
                  {i + 1}. {w.workload_name}
                </option>
              ))}
            </select>
          </label>
          <div className="segments" aria-hidden="true">
            {segments.map((s) => (
              <i
                key={s.label}
                style={{
                  background: s.color,
                  width: (Math.max(0, s.value) * 100) / (total || 1) + '%',
                }}
              />
            ))}
          </div>
          {segments.map((s) => (
            <div className="legend" key={s.label}>
              <i style={{ background: s.color }} />
              {s.label}
              <b>{money(s.value * scale)}</b>
            </div>
          ))}
        </div>
      </section>
      {(high || low) && (
        <section className="offer">
          <div>
            <h2>
              {high
                ? 'Explore committed capacity with Meterline'
                : amount === 0
                  ? 'No lower-cost option found'
                  : 'Your estimated savings are under $50/month'}
            </h2>
            <p>
              {high
                ? 'Ask about a capacity commitment. The hypothetical 20% list-price discount is separate from your savings.'
                : 'Keep your current setup if switching costs outweigh savings. Register interest in price drops for your stack.'}
            </p>
          </div>
          <button
            className="primary"
            onClick={() => open(high ? 'call' : 'alerts')}
          >
            {high ? 'Request a call' : 'Tell me when prices drop'}
            <ArrowUpRight size={17} />
          </button>
        </section>
      )}
      <h2 className="sectionTitle">Workload breakdown</h2>
      {r.workloads.map((w, i) => {
        const plan = w.recommended_option
        const traffic = plan.routing_details
        const extra = w.meterline_after_optimization
        return (
          <details open key={i} className="sheet workload">
            <summary>
              <div>
                <h2>{w.workload_name}</h2>
                <small>
                  {w.current_model_name} ·{' '}
                  {money(Number(w.baseline_monthly_cost) * scale)}/{unit}
                </small>
              </div>
              <div>
                <b>
                  Save {money(Number(plan.monthly_savings) * scale)}/{unit}
                </b>
                <ChevronDown size={18} />
              </div>
            </summary>
            <h3>
              {traffic
                ? 'Route ' +
                  Number(traffic.routing_percentage).toFixed(1) +
                  '% to '
                : plan.strategy === 'keep_current'
                  ? 'Keep '
                  : 'Switch to '}
              {plan.model_name} · {money(Number(plan.monthly_cost) * scale)}/
              {unit}
            </h3>
            <p>{plan.reason}</p>
            {w.comparison.length > 0 ? (
              <>
                <h3>Single-model options</h3>
                {w.comparison.map((m, j) => (
                  <div key={j} className="option">
                    <div>
                      <b>{m.name}</b>
                      <small>
                        {m.provider} · Tier {m.tier} / 3
                      </small>
                    </div>
                    <small>
                      {m.current
                        ? 'No migration'
                        : m.provider === workloads[i].provider
                          ? 'Same provider, retest outputs'
                          : 'New provider, check integration and data policy'}
                    </small>
                    <b>
                      {money(Number(m.cost) * scale)}/{unit}
                    </b>
                  </div>
                ))}
              </>
            ) : (
              <p>
                No comparable models within the current quality and token
                limits.
              </p>
            )}
            <p>
              Meterline alone at {w.meterline.discount_percentage}% off the
              original list price would cost{' '}
              {money(Number(w.meterline.monthly_cost) * scale)}/{unit}. Excluded
              from totals.
            </p>
            {extra && (
              <p>
                <b>Meterline after optimization (hypothetical)</b>{' '}
                If all optimized spend qualifies for another{' '}
                {extra.discount_percentage}% off, save an extra{' '}
                <b>{money(Number(annual ? extra.annual_savings : extra.monthly_savings))}/{unit}</b>
                {' '}and pay {money(Number(annual ? extra.annual_cost : extra.monthly_cost))}/{unit}.
                Excluded from totals. Confirm eligibility before committing.
              </p>
            )}
          </details>
        )
      })}
      <p>
        We compare switching and split routing separately, then apply batch
        pricing to eligible requests and caching to the remaining traffic.
        Assumptions include 70% cache hits and 30% routable traffic where
        eligible. Task tiers are estimates (1 basic, 2 balanced, 3 frontier).
        Test quality before migration. Figures are rounded for display.
      </p>
      <dialog
        ref={modal}
        onCancel={(e) => {
          if (busy) e.preventDefault()
        }}
      >
        <button
          aria-label="Close"
          disabled={busy}
          onClick={() => modal.current?.close()}
        >
          <X />
        </button>
        <h2>{captions[mode]}</h2>
        {saved && (
          <div className="saved">
            <p role="status">{status[saved.email_status]}</p>
            <a href={saved.url} target="_blank" rel="noreferrer">
              Open saved report ↗
            </a>
            <input
              aria-label="Public URL"
              readOnly
              value={saved.url}
              onFocus={(e) => e.target.select()}
            />
            <button
              onClick={async () => {
                try {
                  await navigator.clipboard.writeText(saved.url)
                  copy(true)
                } catch {
                  tell('Select the link above and copy it manually.')
                }
              }}
            >
              <Copy size={16} />
              {copied ? 'Copied' : 'Copy link'}
            </button>
          </div>
        )}
        {(!saved || mode !== 'link') && (
          <form
            key={mode}
            onSubmit={(e) => {
              e.preventDefault()
              void submit(e.currentTarget)
            }}
          >
            <p>
              Anyone with the new link can see models, volumes and estimated
              savings. Workload names and contact details stay off the public
              page.
            </p>
            {mode !== 'link' && (
              <>
                <label>
                  Email
                  <input type="email" required name="email" maxLength={254} />
                </label>
                <label>
                  Company (optional)
                  <input name="company" maxLength={100} />
                </label>
                <label>
                  Role (optional)
                  <input name="role" maxLength={80} />
                </label>
                <label>
                  Monthly AI spend (optional)
                  <select name="spend">
                    <option value="">Prefer not to say</option>
                    <option value="under500">Under $500</option>
                    <option value="500-5000">$500–$5,000</option>
                    <option value="5000-25000">$5,000–$25,000</option>
                    <option value="25000+">$25,000+</option>
                  </select>
                </label>
                <p>
                  We store your details for report delivery
                  {mode === 'call'
                    ? ' and a call request'
                    : mode === 'alerts'
                      ? ' and a price-alert signup'
                      : ''}
                  .{' '}
                  {mode === 'alerts'
                    ? 'Automated alerts are not active yet.'
                    : mode === 'call'
                      ? 'Meterline is a demo. No meeting is booked.'
                      : ''}
                </p>
              </>
            )}
            <button className="primary" disabled={busy}>
              {busy ? 'Saving…' : captions[mode]}
            </button>
          </form>
        )}
        {error && <p role="alert">{error}</p>}
      </dialog>
    </>
  )
}
