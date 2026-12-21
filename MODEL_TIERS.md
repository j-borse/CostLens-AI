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

## Task matrix

Read each row as a proposed minimum evaluation tier for the indicated task. The linked provider material describes the model family. All numeric assignments are engineering judgments. I apply a higher bar to code and multi-step tasks because a single invalid operation can break a workflow. Constrained labels are easier to check, hence several small models qualify for balanced extraction. Zero excludes that pairing for insufficient evidence. Revalidate with a task-specific replay set before rollout.

| Model and source | Chat | Classification | Summary | Code | RAG | Agent |
|---|---:|---:|---:|---:|---:|---:|
| [GPT-6.3 Astra](https://developers.openai.com/api/docs/models) | 3 | 3 | 3 | 3 | 3 | 3 |
| [GPT-6.2 Sol](https://developers.openai.com/api/docs/models) | 2 | 2 | 2 | 2 | 2 | 2 |
| [GPT-6 Luna](https://developers.openai.com/api/docs/models) | 1 | 2 | 1 | 1 | 1 | 0 |
| [Claude Fable 5.2](https://platform.claude.com/docs/en/models/overview) | 3 | 3 | 3 | 3 | 3 | 3 |
| [Claude Sonnet 5.5](https://platform.claude.com/docs/en/models/overview) | 2 | 2 | 2 | 2 | 2 | 2 |
| [Claude Haiku 5.5](https://platform.claude.com/docs/en/models/overview) | 1 | 2 | 1 | 0 | 1 | 0 |
| [Gemini 4 Carbon](https://blog.google/innovation-and-ai/models-and-research/gemini-models/introducing-gemini-4-carbon/) | 3 | 3 | 3 | 3 | 3 | 3 |
| [Gemini 4 Neon](https://blog.google/innovation-and-ai/models-and-research/gemini-models/introducing-gemini-4-neon/) | 2 | 2 | 2 | 2 | 2 | 2 |
| [Gemini 3.5 Flash-Lite](https://blog.google/innovation-and-ai/models-and-research/gemini-models/gemini-3-6-flash-3-5-flash-lite-3-5-flash-cyber/) | 1 | 2 | 1 | 0 | 1 | 0 |
| [Mistral Large 4](https://docs.mistral.ai/models/mistral-large-4-0) | 2 | 2 | 2 | 3 | 2 | 2 |
| [Mistral Small 4](https://docs.mistral.ai/models/mistral-small-4-0-26-03) | 2 | 2 | 2 | 2 | 2 | 1 |
| [Ministral 3 3B](https://docs.mistral.ai/models/ministral-3-3b-25-12) | 1 | 1 | 1 | 0 | 0 | 0 |
| [DeepSeek V4 Pro](https://api-docs.deepseek.com/news/news260813/) | 2 | 2 | 2 | 3 | 2 | 3 |
| [DeepSeek V4.1 Flash](https://api-docs.deepseek.com/news/news261214/) | 2 | 2 | 2 | 2 | 2 | 2 |
| [Kimi K3.1 Pro](https://www.together.ai/models/kimi-k3-1-pro) | 3 | 2 | 2 | 3 | 2 | 3 |
| [DeepSeek V4.1 Flash 1214 (Together)](https://www.together.ai/models/deepseek-v4-1-flash-1214) | 2 | 2 | 2 | 2 | 2 | 2 |
| [DeepSeek V4 Pro 0813 (DeepInfra)](https://deepinfra.com/deepseek-ai/DeepSeek-V4-Pro-0813) | 2 | 2 | 2 | 3 | 2 | 3 |
| [Qwen3.5 9B (DeepInfra)](https://deepinfra.com/Qwen/Qwen3.5-9B) | 1 | 1 | 1 | 1 | 1 | 0 |
| [Qwen3.5 9B](https://www.together.ai/models/qwen3-5-9b) | 1 | 1 | 1 | 1 | 1 | 0 |
| [DeepSeek V3.2](https://deepinfra.com/deepseek-ai/DeepSeek-V3.2) | 2 | 2 | 2 | 2 | 2 | 2 |

## Reading the tiers

For example, [Anthropic describes Haiku 5.5](https://platform.claude.com/docs/en/about-claude/pricing) as suited to high-volume classification. I assign tier 2 for that bounded task because a reviewer can score a fixed set of labels against known answers. I leave agentic work at zero because the same evidence does not establish reliable tool use across multiple steps. For a real migration, compare per-label errors, especially missed escalations, on the same held-out tickets for both models.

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
| Kimi K3.1 Pro | Long-context tool use and coding support a frontier trial for agent tasks. I keep extraction, summarisation and retrieval at tier 2 pending task-specific tests. |
| DeepSeek V4.1 Flash 1214 (Together) | Same release as the direct Flash snapshot. Hosting changes billing, so I retain the same task scores. |
| DeepSeek V4 Pro 0813 (DeepInfra) | Same release as direct Pro. I keep its coding and agent ratings across hosts. |
| Qwen3.5 9B (DeepInfra) | Same small-model baseline as the Together deployment. I would test bounded outputs first and exclude autonomous workflows. |
| Qwen3.5 9B | Lightweight multimodal reasoning |

## Official Evidence Sources

- OpenAI:
  https://developers.openai.com/api/docs/models
  https://developers.openai.com/api/docs/guides/model-selection

- Anthropic:
  https://platform.claude.com/docs/en/models/overview

- Google:
  https://aistudio.google.com/docs/pricing#gemini-4-carbon
  https://aistudio.google.com/docs/pricing#gemini-4-neon
  https://ai.google.dev/gemini-api/docs/pricing

- Mistral:
  https://docs.mistral.ai/models
  https://docs.mistral.ai/inference/model-selection

- DeepSeek:
  https://api-docs.deepseek.com/news/news260813/
  https://api-docs.deepseek.com/news/news261214/
  https://deepinfra.com/deepseek-ai/DeepSeek-V3.2

- Together AI:
  https://www.together.ai/models/kimi-k3-1-pro
  https://www.together.ai/models/deepseek-v4-1-flash-1214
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
