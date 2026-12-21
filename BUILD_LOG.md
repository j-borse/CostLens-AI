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

## Day 2 — 2026-12-17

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

## Day 3 — 2026-12-18

**Hours worked:** 5 hours

**Shipped today:** Integrated Gemini-powered natural
language workload extraction with structured JSON output,
strict backend validation, editable inferred fields,
and manual fallback support.

Implemented persistent AI usage accounting with a
$5 rolling daily application budget and endpoint-specific
request rate limiting.

Connected the React frontend to the FastAPI backend and
implemented workload management, cost comparisons,
recommendations, and savings breakdowns.

Successfully completed 120 automated backend tests
and manually verified single and multiple workload
optimization scenarios.

**Learned:** AI-generated structured outputs require
independent application-level validation. Separating
AI extraction from deterministic financial calculations
makes results easier to verify.

Learned how database transactions, budget reservations,
and rate limiting help control API usage.

**Stuck on:** The virtual environment activation script
was empty and required regeneration. Gemini rejected
the initial complex JSON schema with an HTTP 400 error.

Resolved the extraction issue by simplifying the
generation schema while preserving strict backend
validation.

Encountered a Rollup dependency file read error during
frontend development and restored the working frontend
environment.

**Tomorrow:** Improve the dashboard and user experience,
implement persistent reports, email capture, shareable
report links, and savings-based calls to action.

## Day 4 — 2026-12-19
**Hours worked:** 3.5 hours

**Shipped today:** Implemented an improved cost comparison
dashboard with monthly and annual views, savings breakdown
charts, light and dark themes, and workload-level comparisons.
Added persistent report storage, shareable report URLs,
dynamic social preview images, lead capture, and transactional
email delivery through Resend. Added an HTML email template
with an inline savings summary for mobile users.

**Learned:** Localhost URLs are device-specific, which affects
report accessibility through email. Learned how to separate
public report data from private contact information and
conditionally load database drivers.

**Stuck on:** Windows Application Control blocked the
PostgreSQL driver's native binary, preventing test collection.
Resolved this by loading the PostgreSQL driver only when
a PostgreSQL connection is configured and retaining SQLite
for local development.

**Testing:** All 130 backend automated tests passed.
Verified report creation, anonymous report access,
preview image generation, lead storage and email delivery.

**Tomorrow:** Configure production database storage,
deploy the application, verify public report accessibility,
review model pricing and complete integration testing.

## Day 5 — 2026-12-20
**Hours worked:** 3

**Shipped today:** Deployed FastAPI to Render and the Vite frontend to Vercel. Moved report storage, lead capture, AI accounting and rate limits to Neon PostgreSQL. Added tab-scoped draft recovery. Ran 136 local tests with four database tests skipped. Checked the production catalog, report storage, Gemini intake and single and multiple comparisons.

**Learned:** Swagger can work while the deployed frontend fails. The production browser sends an origin that needs to match the API configuration.

**Stuck on:** The comparison preflight returned 400 until I configured FRONTEND_URL on Render. An intake request fell back to manual entry before a later request succeeded. I also tested the saved-link fallback after email rejection.

**Tomorrow:** Review the submission against the brief, finish documentation, check mobile Lighthouse scores and prepare the demo.

## Day 6 — 2026-12-21
**Hours worked:** 5

**Shipped today:** Published the technical documentation, go-to-market plan, unit economics, screenshots, demo video and mobile Lighthouse report. Updated the model catalog request to wait up to 90 seconds per attempt and retry once on transient failures. Added a loading message and deployed the fix. Frontend lint and build passed. The local backend run passed 136 tests and skipped four PostgreSQL tests. A separate run with disposable PostgreSQL passed all 140.

**Learned:** The catalog returned a 502 and later took about 41 seconds to respond, close to the previous 45-second timeout. I limited automatic retries to the read-only catalog request because replaying a submission could create duplicate reports or send another email.

**Stuck on:** I contacted roughly 8–10 people on LinkedIn. The only respondent said they did not use a paid LLM. I have no qualifying customer interviews yet.

**Tomorrow:** Follow up with potential interviewees and ask for introductions to engineers who manage paid LLM usage. Check which savings estimates they would trust enough to test.
