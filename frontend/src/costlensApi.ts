export type Model = { id: string; name: string; provider: string }
export const numbers = {
  monthly_requests: ['Requests / month', 1, 1_000_000_000],
  input_tokens: ['Input tokens / request', 1, 100_000],
  output_tokens: ['Output tokens / request', 0, 100_000],
  repeated_prefix_percentage: ['Repeated prefix (%)', 0, 100],
  batch_eligible_percentage: ['Batch eligible (%)', 0, 100],
} as const
export const tasks = {
  chat: 'Chat',
  classification_extraction: 'Classification / extraction',
  summarization: 'Summarization',
  code_generation: 'Code generation',
  rag_qa: 'Retrieval / Q&A',
  agentic_multi_step: 'Multi-step agent',
}
export const qualities = {
  must_stay_frontier: 'Frontier required',
  good_enough_is_fine: 'Balanced',
  cheapest_that_works: 'Lowest acceptable cost',
}
export type Field =
  | keyof typeof numbers
  | 'name'
  | 'provider'
  | 'model_id'
  | 'task_type'
  | 'quality_requirement'
export type Raw = Partial<Record<Field, number | string | null>> & {
  inferred_fields?: Field[]
}
export type Review = {
  workload: Raw
  issues: { field: string; message: string }[]
  missing_fields: string[]
}
type Intake = {
  ready_for_calculation: boolean
  workloads: Review[]
  message: string
}
type Plan = {
  strategy: string
  monthly_savings: string
  annual_savings: string
  model_name: string
  provider: string
  monthly_cost: string
  model_switch_savings: string
  routing_savings: string
  batch_savings: string
  cache_savings: string
  reason: string
  routing_details?: { routing_percentage: string } | null
}
export type Report = {
  total_baseline_monthly_cost: string
  total_optimized_monthly_cost: string
  total_monthly_savings: string
  total_annual_savings: string
  savings_percentage: string
  workloads: {
    workload_name: string
    current_model_name: string
    baseline_monthly_cost: string
    recommended_option: Plan
    comparison: {
      name: string
      tier: number
      provider: string
      cost: string
      current: boolean
    }[]
    meterline: { monthly_cost: string; discount_percentage: string }
    meterline_after_optimization?: {
      discount_percentage: string
      monthly_cost: string
      monthly_savings: string
      annual_cost: string
      annual_savings: string
    }
  }[]
}
const root = (import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000')
  .replace(/\/+$/, '')
  .replace(/\/api$/, '')
async function request<T>(path: string, data?: unknown): Promise<T> {
  const response = await fetch(root + '/api/' + path, {
    signal: AbortSignal.timeout(path === 'models' ? 90000 : 45000),
    ...(data
      ? {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(data),
        }
      : {}),
  })
  if (path === 'models' && [502, 503, 504].includes(response.status))
    throw new CatalogUnavailable()
  if (response.status === 429)
    throw Error(
      'Request limit reached. Try again in ' +
        (response.headers.get('Retry-After') || 60) +
        ' seconds.',
    )
  if (!response.ok) {
    const detail = (await response.json().catch(() => ({}))).detail
    if (Array.isArray(detail))
      throw new Error(
        detail.map((d) => d.loc.slice(1).join('.') + ' — ' + d.msg).join(' · '),
      )
    throw new Error(
      'API returned ' + response.status + '. Check the inputs and try again.',
    )
  }
  return response.json()
}
export async function getCatalog() {
  // Only retry the read-only catalog request. Never replay submissions.
  try {
    return await loadCatalog()
  } catch (error) {
    if (
      !(error instanceof TypeError) &&
      !(error instanceof DOMException && error.name === 'TimeoutError') &&
      !(error instanceof CatalogUnavailable)
    )
      throw error
    await new Promise((resolve) => setTimeout(resolve, 3000))
    return loadCatalog()
  }
}
class CatalogUnavailable extends Error {}
async function loadCatalog() {
  const data = await request<Model[] | { models: Model[] }>('models')
  const list = Array.isArray(data) ? data : data.models
  if (!list?.length) throw Error('No models')
  return list
}
export const extract = (description: string) =>
  request<Intake>('intake', { description })
export const optimize = (workloads: Raw[]) =>
  request<Report>('compare', { workloads })
export type Saved = {
  url: string
  email_status:
    'disabled' | 'accepted' | 'unconfirmed' | 'rejected' | 'not_requested'
}
export const publish = (workloads: Raw[], lead?: Record<string, string>) =>
  request<Saved>('reports', { workloads, publish: true, lead })
