# CostLens AI - Pricing Sources

Catalog snapshot: 2026-12-21
Currency: USD
Billing unit: 1,000,000 tokens

## Catalog Overview

- Total model entries: 20
- Total billing providers: 7
- Pricing type: Standard paid text inference

The catalog includes OpenAI, Anthropic, Google,
Mistral, DeepSeek, Together AI and DeepInfra.

DeepSeek V3.2 is hosted by DeepInfra and is recorded
under its actual billing provider.

## 1. OpenAI

| Model | Input | Output | Cache read | 30m cache write | 12h cache write | Batch input | Batch output |
|---|---:|---:|---:|---:|---:|---:|---:|
| GPT-6.3 Astra | $8.00 | $40.00 | $0.40 | $10.00 | $20.00 | $4.00 | $20.00 |
| GPT-6.2 Sol | $2.00 | $10.00 | $0.10 | $2.50 | $5.00 | $1.00 | $5.00 |
| GPT-6 Luna | $0.10 | $0.50 | $0.01 | $0.125 | $0.25 | $0.05 | $0.25 |

Official sources:

- https://developers.openai.com/api/docs/pricing
- https://developers.openai.com/api/docs/guides/prompt-caching

Checked: 2026-12-17

Conditions:

- Standard short-context pricing is used.
- The minimum cacheable prefix is 1,024 tokens.
- A 30-minute cache write costs 1.25 times the
  standard input rate.
- A 12-hour cache write costs 2.5 times the
  standard input rate.
- Batch rates are 50% below standard token rates.
- Cache hits depend on matching prefixes and
  cache retention.
- Cache-write costs must be included when calculating
  potential savings.


## 2. Anthropic

| Model | Input | Output | Cache read | 5m cache write | 1h cache write | Batch input | Batch output |
|---|---:|---:|---:|---:|---:|---:|---:|
| Claude Fable 5.2 | $8.00 | $40.00 | $0.20 | $10.00 | $16.00 | $4.00 | $20.00 |
| Claude Sonnet 5.5 | $2.00 | $10.00 | $0.10 | $2.50 | $4.00 | $1.00 | $5.00 |
| Claude Haiku 5.5 | $0.10 | $0.50 | $0.01 | $0.125 | $0.20 | $0.05 | $0.25 |

Official sources:

- https://platform.claude.com/docs/en/about-claude/pricing
- https://platform.claude.com/docs/en/build-with-claude/prompt-caching
- https://platform.claude.com/docs/en/build-with-claude/batch-processing

Checked: 2026-12-17

Conditions:

- The listed models require a minimum cacheable
  prefix of 512 tokens.
- Five-minute cache writes cost 1.25 times the
  standard input rate.
- One-hour cache writes cost twice the input rate.
- Cache-read prices differ between models.
- Batch processing provides a 50% token discount.
- Claude Haiku 5.5 rates in this catalog apply to
  prompts of up to 100,000 input tokens.


## 3. Google Gemini

| Model | Input | Output | Cache read | Batch input | Batch output |
|---|---:|---:|---:|---:|---:|
| Gemini 4 Carbon | $4.00 | $20.00 | $0.20 | $2.00 | $10.00 |
| Gemini 4 Neon | $3.00 | $15.00 | $0.15 | $1.50 | $7.50 |
| Gemini 3.5 Flash-Lite | $0.30 | $2.50 | $0.03 | $0.15 | $1.25 |

Official sources:

- https://aistudio.google.com/docs/pricing
- https://aistudio.google.com/docs/caching

Checked: 2026-12-17

Conditions:

- Gemini 4 Carbon and Neon support implicit caching
  with a minimum prefix of 4,096 tokens.
- Their documented current implicit caching discount
  is 95% on eligible cached input tokens.
- Cache retention and cache hits are not guaranteed.
- Gemini 3.5 Flash-Lite lists explicit cache storage
  at $1.00 per million cached tokens per hour.
- Flash-Lite cache savings must include applicable
  storage costs. Automatic cache recommendations
  remain disabled until eligibility and storage
  assumptions are fully implemented.
- Batch pricing is 50% below standard token pricing
  for the listed models.
- Billable output includes thinking tokens.
- Future announced pricing changes are not applied
  before their effective dates.


## 4. Mistral AI

| Model | Input | Output | Cache read | Batch input | Batch output |
|---|---:|---:|---:|---:|---:|
| Mistral Large 4 | $0.70 | $2.10 | $0.07 | $0.35 | $1.05 |
| Mistral Small 4 | $0.15 | $0.60 | Unconfirmed | $0.075 | $0.30 |
| Ministral 3 3B | $0.10 | $0.10 | Unconfirmed | $0.05 | $0.05 |

Official sources:

- https://docs.mistral.ai/inference/pricing
- https://docs.mistral.ai/resources/faq
- https://docs.mistral.ai/inference/batch-processing
- https://docs.mistral.ai/inference/conversations/advanced/prompt-caching

Checked: 2026-12-17

Conditions:

- Mistral documents a 50% batch discount for its models.
- Cached input pricing for Mistral Large 4 is available.
- Retrieved official pricing snapshots were inconsistent
  about cached input pricing for Mistral Small 4 and
  Ministral 3 3B.
- Automatic caching savings for these two models are
  therefore disabled until their eligibility and rates
  are confirmed.
- No batch and cache discounts are combined unless the
  applicable pricing conditions are verified.


## 5. DeepSeek

### Peak pricing used by CostLens AI

| Model | Input cache miss | Output | Input cache hit |
|---|---:|---:|---:|
| DeepSeek V4 Pro | $1.32 | $3.96 | $0.044 |
| DeepSeek V4.1 Flash | $0.30 | $1.20 | $0.006 |

### Published off-peak pricing

| Model | Input cache miss | Output | Input cache hit |
|---|---:|---:|---:|
| DeepSeek V4 Pro | $0.66 | $1.98 | $0.022 |
| DeepSeek V4.1 Flash | $0.15 | $0.60 | $0.003 |

Official sources:

- https://api-docs.deepseek.com/quick_start/pricing/
- https://api-docs.deepseek.com/guides/kv_cache/

Checked: 2026-12-17

Conditions:

- Peak pricing is used as the conservative baseline.
- Off-peak rates are 50% below peak rates.
- Eligible off-peak usage depends on the provider's
  scheduling and holiday rules.
- Context caching is enabled by default.
- Cache hits depend on reusable prompt prefixes.
- Off-peak pricing is not treated as a batch discount.
- No separate batch discount is applied without
  verified availability and pricing.


## 6. Together AI

| Model | Input | Output | Cache read | Batch discount |
|---|---:|---:|---:|---:|
| Kimi K3.1 Pro | $2.00 | $10.00 | $0.20 | Not applied |
| DeepSeek V4.1 Flash 1214 (Together) | $0.24 | $0.96 | $0.0048 | Not applied |
| Qwen3.5 9B | $0.17 | $0.25 | Unconfirmed | Not applied |

Checked 2026-12-21 against [Together serverless pricing](https://www.together.ai/pricing). The [Qwen3.7 Plus page](https://www.together.ai/models/qwen37-plus) marks that offering unavailable on serverless. Qwen4 Max also lacked a current listing in the checked serverless table. This snapshot uses listed offerings only. The calculator omits cache and batch savings here until eligibility rules are confirmed.

## 7. DeepInfra

| Model | Input | Output | Cache read |
|---|---:|---:|---:|
| DeepSeek V4 Pro 0813 (DeepInfra) | $1.30 | $2.60 | $0.10 |
| DeepSeek V3.2 | $0.26 | $0.38 | $0.13 |
| Qwen3.5 9B (DeepInfra) | $0.10 | $0.15 | Unconfirmed |

Checked standard rates on 2026-12-21 against [DeepInfra pricing](https://deepinfra.com/pricing). The Flex example below covers V3.2 only.

### Flex pricing

| Model | Flex input | Flex output | Flex cached input |
|---|---:|---:|---:|
| DeepSeek V3.2 | $0.208 | $0.304 | $0.104 |

Official sources:

- https://deepinfra.com/deepseek-ai/DeepSeek-V3.2
- https://deepinfra.com/pricing

Checked: 2026-12-17

Conditions:

- Standard serverless pricing is used for the baseline.
- Flex pricing is 20% below standard pricing.
- Flex requests can experience delays or failures
  during high demand.
- Flex pricing is documented separately and is not
  automatically treated as guaranteed 24-hour
  batch processing.
- Cache savings require verified eligibility.


## Meterline Committed Capacity

Assumed discount: 20%

Source: Credex Web Development Intern Assignment,
Round 1, LLM Cost Optimizer, page 3.

Meterline is a fictional company used in the
assignment.

The 20% discount is an assignment assumption,
not a verified commercial offer.

Committed-capacity savings are reported as a separate
hypothetical scenario and are not guaranteed.


## Calculation Assumptions

- All token prices are in USD per one million tokens.
- Standard paid text inference is the baseline.
- Reasoning tokens should be included in billable
  output token estimates where applicable.
- Taxes, currency conversion, tool-use charges,
  dedicated capacity and network fees are excluded.
- Alternative model costs initially assume the same
  input and output token counts.
- Repeated prompt percentage is not the same as
  cache-hit percentage.
- Cache-write and storage charges must be included
  whenever applicable.


## Double-Counting Prevention

1. Calculate current model expenditure.
2. Evaluate model switching and routing alternatives.
3. Recalculate costs for the selected configuration.
4. Apply verified batch discounts to eligible traffic.
5. Apply cache savings only to eligible requests.
6. Calculate the fictional committed-capacity scenario
   separately.

Until combined pricing has been verified, cache and
batch discounts are applied to separate traffic
segments rather than stacked on the same tokens.

Each saving is calculated as the difference between
the cost before and after applying that optimization.


## Catalog Limitations

The catalog contains 20 billable offerings across seven providers. Six have flagship, mid and small options in this selection. DeepSeek direct has only Pro and Flash on the [official API price list](https://api-docs.deepseek.com/quick_start/pricing/). Older aliases would duplicate current endpoints. DeepInfra bills V3.2 separately. Provider categories describe the selection in this calculator. Several hosts serve the same underlying weights.

Where cache eligibility, discount rates or service
conditions cannot be verified, the relevant savings
are not automatically applied.

Current prices may change after the verification date.

This file documents the pricing research. Discount
algorithms must be implemented and tested separately
before their savings estimates are exposed to users.

## Verification scope

The 2026-12-21 review covers standard text input and output rates for all 20 offerings. The original sections retain their dates for discount conditions. An omitted discount means the calculator uses list prices for that lever. Provider promotions, cache eligibility and negotiated terms require separate confirmation.

## Engine rate index

Amounts are USD per million text tokens. Dates in this index apply to base prices only.

- GPT-6.3 Astra (OpenAI): input $8.00 / output $40.00 per 1M tokens — https://developers.openai.com/api/docs/pricing — checked 2026-12-21. Cache read $0.40, write or miss $10.00. Batch 50% off.
- GPT-6.2 Sol (OpenAI): input $2.00 / output $10.00 per 1M tokens — https://developers.openai.com/api/docs/pricing — checked 2026-12-21. Cache read $0.10, write or miss $2.50. Batch 50% off.
- GPT-6 Luna (OpenAI): input $0.10 / output $0.50 per 1M tokens — https://developers.openai.com/api/docs/pricing — checked 2026-12-21. Cache read $0.01, write or miss $0.125. Batch 50% off.
- Claude Fable 5.2 (Anthropic): input $8.00 / output $40.00 per 1M tokens — https://platform.claude.com/docs/en/about-claude/pricing — checked 2026-12-21. Cache read $0.20, write or miss $10.00. Batch 50% off.
- Claude Sonnet 5.5 (Anthropic): input $2.00 / output $10.00 per 1M tokens — https://platform.claude.com/docs/en/about-claude/pricing — checked 2026-12-21. Cache read $0.10, write or miss $2.50. Batch 50% off.
- Claude Haiku 5.5 (Anthropic): input $0.10 / output $0.50 per 1M tokens — https://platform.claude.com/docs/en/about-claude/pricing — checked 2026-12-21. Cache read $0.01, write or miss $0.125. Batch 50% off.
- Gemini 4 Carbon (Google): input $4.00 / output $20.00 per 1M tokens — https://aistudio.google.com/docs/pricing — checked 2026-12-21. Cache read $0.20, write or miss $4.00. Batch 50% off.
- Gemini 4 Neon (Google): input $3.00 / output $15.00 per 1M tokens — https://aistudio.google.com/docs/pricing — checked 2026-12-21. Cache read $0.15, write or miss $3.00. Batch 50% off.
- Gemini 3.5 Flash-Lite (Google): input $0.30 / output $2.50 per 1M tokens — https://aistudio.google.com/docs/pricing — checked 2026-12-21. Batch 50% off.
- Mistral Large 4 (Mistral): input $0.70 / output $2.10 per 1M tokens — https://docs.mistral.ai/models/mistral-large-4-0 — checked 2026-12-21. Cache read $0.07, write or miss $0.70. Batch 50% off.
- Mistral Small 4 (Mistral): input $0.15 / output $0.60 per 1M tokens — https://docs.mistral.ai/models/mistral-small-4-0-26-03 — checked 2026-12-21. Batch 50% off.
- Ministral 3 3B (Mistral): input $0.10 / output $0.10 per 1M tokens — https://docs.mistral.ai/models/ministral-3-3b-25-12 — checked 2026-12-21. Batch 50% off.
- DeepSeek V4 Pro (DeepSeek): input $1.32 / output $3.96 per 1M tokens — https://api-docs.deepseek.com/quick_start/pricing/ — checked 2026-12-21. Cache read $0.044, write or miss $1.32.
- DeepSeek V4.1 Flash (DeepSeek): input $0.30 / output $1.20 per 1M tokens — https://api-docs.deepseek.com/quick_start/pricing/ — checked 2026-12-21. Cache read $0.006, write or miss $0.30.
- Kimi K3.1 Pro (Together AI): input $2.00 / output $10.00 per 1M tokens — https://www.together.ai/models/kimi-k3-1-pro — checked 2026-12-21.
- DeepSeek V4.1 Flash 1214 (Together) (Together AI): input $0.24 / output $0.96 per 1M tokens — https://www.together.ai/models/deepseek-v4-1-flash-1214 — checked 2026-12-21.
- Qwen3.5 9B (Together AI): input $0.17 / output $0.25 per 1M tokens — https://www.together.ai/models/qwen3-5-9b — checked 2026-12-21.
- DeepSeek V3.2 (DeepInfra): input $0.26 / output $0.38 per 1M tokens — https://deepinfra.com/deepseek-ai/DeepSeek-V3.2 — checked 2026-12-21.
- DeepSeek V4 Pro 0813 (DeepInfra) (DeepInfra): input $1.30 / output $2.60 per 1M tokens — https://deepinfra.com/deepseek-ai/DeepSeek-V4-Pro-0813 — checked 2026-12-21.
- Qwen3.5 9B (DeepInfra) (DeepInfra): input $0.10 / output $0.15 per 1M tokens — https://deepinfra.com/Qwen/Qwen3.5-9B — checked 2026-12-21.
