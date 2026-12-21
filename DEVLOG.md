# CostLens AI development log

This log connects implementation decisions to the changes and checks behind them. [BUILD_LOG.md](BUILD_LOG.md) records daily hours, blockers and next steps.

## 16 December 2026 — Establish a working build

Set up the React and TypeScript frontend, FastAPI backend, health tests and continuous integration. Windows Application Control blocked a native build dependency. Using the Rollup WebAssembly package allowed the production build to run without disabling Windows security.

Commit `ab46eb2` introduced the project and CI. Commit `350f9de` recorded the first day.

## 17 December 2026 — Make estimates reproducible

Separated model pricing, task suitability and cost arithmetic. The engine compares a full model switch against split routing. It prices batch traffic first and considers caching on the remaining traffic. This keeps two discounts from claiming the same tokens. The backend suite reached 83 passing tests in `ae5eb20`.

## 18 December 2026 — Put review before calculation

Gemini rejected the initial response schema. Simplifying the generation schema and checking the returned fields in Python made it possible to keep strict input validation. Users can edit inferred fields or enter the workload manually. The cost engine never asks Gemini to calculate savings. Commit `c5d06d1` included intake and abuse protection.

## 19 December 2026 — Separate reports from contact details

Added the comparison dashboard, public report snapshots, preview images and optional email delivery in `219581d`. The public snapshot includes volumes, model choices and estimates. It omits contact details and custom workload names. Saving the report before sending email leaves a usable link if delivery fails.

## 20 December 2026 — Deploy and preserve state

Deployed the [calculator](https://cost-lens-ai.vercel.app/) on Vercel and the API on Render. Configured the frontend origin for cross-origin requests. Moved budget and rate-limit accounting to shared PostgreSQL storage in `74f2356`. Added tab-scoped draft recovery in `f86862d`. Commit `098ab9b` recorded deployment checks.

## 21 December 2026 — Test recovery and review assumptions

Published the [demo](docs/demo.mp4), screenshots, Lighthouse report and product documents in `8f15fab`. A live catalog request returned 502 and a later request took about 41 seconds. Commit `7885469` gave the catalog up to 90 seconds per attempt and one retry for transient failures. The browser does not automatically retry submissions.

Commit `7d287eb` expanded the catalog to 20 billable offerings and added a conditional Meterline estimate. For the support example, the optimized monthly bill is $35.172. If the whole amount qualifies for another 20% off, the extra saving is $7.0344 and the remaining bill is $28.1376. The headline savings exclude this assumption.

### Verification and open work

- The local backend run passed 139 tests and skipped four PostgreSQL cases. A separate run against disposable PostgreSQL passed all 143 tests with two warnings.
- Both [CI jobs for 8fe2d14](https://github.com/j-borse/CostLens-AI/actions/runs/50846591118) passed. The deployed manual comparison showed $864.83 monthly savings and $10,377.94 annual savings. See [TESTS.md](TESTS.md).
- [Pricing sources](PRICING_SOURCES.md) distinguish the two direct DeepSeek offerings from hosted alternatives. [Task tiers](MODEL_TIERS.md) require validation on representative workloads.
- [Customer outreach](CUSTOMER_CONVERSATIONS.md) has yielded zero qualifying interviews so far. The three required interviews remain outstanding. External email delivery to an independent recipient also remains unverified.
