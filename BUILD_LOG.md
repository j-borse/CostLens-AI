# CostLens AI - Build Log

## Day 1 — 2026-12-16
**Hours worked:** 4 hours

**Shipped today:** Initialized the project repository,
configured React with TypeScript and Tailwind CSS,
created the Python 3.14 virtual environment, implemented
the FastAPI backend, connected the frontend and backend,
and added three automated API tests. Completed ESLint,
TypeScript checks, and the frontend production build,
Pushed the initial project to GitHub and successfully
verified both frontend and backend CI workflows.

**Learned:** Using the latest dependency versions does
not always guarantee compatibility. Production builds
can expose dependency issues that do not appear during
development. Learned how to investigate native binary
errors and use a WebAssembly alternative.

**Stuck on:** Windows Application Control blocked the
Rolldown native binding. Reinstalling dependencies did
not resolve the issue. Switching to Vite 7.3.8 fixed
the development server, but the production build was
blocked by Rollup's native binary.

Used the official Rollup WebAssembly alternative through
an npm override. Subsequently resolved a missing fdir
dependency file. The production build then succeeded
without disabling Windows security.

**Tomorrow:** Research official model pricing, define
workload schemas, build the model catalog, and implement
the deterministic cost calculation engine.

## Day 2 - 2026-12-17

**Hours worked:** 5 hours

**Shipped today:** Expanded the pricing catalog to
18 AI models, implemented workload validation,
baseline cost calculations, task-specific quality
filtering, model recommendations, prompt caching,
batch processing, smart routing simulation, and
a combined optimization engine.

Added a separate hypothetical Meterline discount
scenario and implemented the /api/calculate and
/api/optimize endpoints.

Completed manual Swagger API verification and
successfully passed all 83 automated backend tests.

**Learned:** Cost optimization requires more than
selecting the cheapest model. Quality requirements,
pricing conditions, caching eligibility, batch
processing, and routing assumptions all affect
the final recommendation.

Learned to evaluate optimization strategies
independently to prevent double-counting and to
handle monetary precision using Decimal arithmetic.

**Stuck on:** Encountered a model catalog import
error during backend startup and a decimal
rounding mismatch during annual savings testing.

Resolved the errors and successfully completed
the backend test suite.

**Tomorrow:** Build AI-powered workload intake
with structured output validation, manual fallback,
API usage controls, and frontend integration.