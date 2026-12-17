# Model Quality Tiers

## Methodology

CostLens AI uses deterministic, task-specific model
suitability tiers.

- Tier 3: Frontier-class evaluation candidate.
- Tier 2: Balanced-quality evaluation candidate.
- Tier 1: Basic or bounded workload candidate.
- Tier 0: Insufficient evidence to recommend.

These tiers are heuristic classifications informed
by provider documentation. They are not measured
accuracy scores or guarantees of equivalent quality.

## Model Evidence

| Model | Evidence and classification rationale |
|---|---|
| GPT-6.3 Astra | Flagship complex reasoning and coding |
| GPT-6.2 Sol | General-purpose coding and workflow balance |
| GPT-6 Luna | Routine, repetitive and extraction tasks |
| Claude Fable 5.2 | Demanding reasoning and long-horizon agents |
| Claude Sonnet 5.5 | Scoped coding and enterprise workloads |
| Claude Haiku 5.5 | High-volume classification and extraction |
| Gemini 4 Carbon | Complex reasoning, coding and agents |
| Gemini 4 Neon | Balanced reasoning and multimodal tasks |
| Gemini 3.5 Flash-Lite | High-volume simple data processing |
| Mistral Large 4 | Agentic coding and advanced reasoning |
| Mistral Small 4 | General instruction and reasoning |
| Ministral 3 3B | Lightweight text and vision tasks |
| DeepSeek V4 Pro | Complex reasoning and agentic workflows |
| DeepSeek V4.1 Flash | Efficient coding and agent tasks |
| DeepSeek V3.2 | Reasoning and tool use, hosted by DeepInfra |
| Qwen4 Max | Flagship long-running agent workloads |
| Qwen3.7 Plus | General coding and multimodal agents |
| Qwen3.5 9B | Lightweight multimodal reasoning |

## Official Evidence Sources

- OpenAI:
  https://developers.openai.com/api/docs/models
  https://developers.openai.com/api/docs/guides/model-selection

- Anthropic:
  https://platform.claude.com/docs/en/models/overview

- Google:
  https://aistudio.google.com/models/carbon
  https://aistudio.google.com/models/neon
  https://ai.google.dev/gemini-api/docs/pricing

- Mistral:
  https://docs.mistral.ai/models
  https://docs.mistral.ai/inference/model-selection

- DeepSeek:
  https://api-docs.deepseek.com/news/news260813/
  https://api-docs.deepseek.com/news/news261214/
  https://deepinfra.com/deepseek-ai/DeepSeek-V3.2

- Together AI:
  https://www.together.ai/models/qwen4-max
  https://www.together.ai/models/qwen37-plus
  https://www.together.ai/models/qwen3-5-9b

## Implementation

The task-specific tier matrix is maintained in:

backend/app/data/model_tiers.json

## Limitations

Provider-level evidence is not a substitute for
workload-specific testing. Cross-provider token
usage, latency and output quality may differ.

Recommendations are evaluation candidates and
should be tested before production migration.