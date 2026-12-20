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

## Day 5 – Production Deployment and Database Integration

**Date:** 20 December 2026
**Hours worked:** 3 hours

### What I shipped
- Deployed the FastAPI backend on Render.
- Deployed the React and TypeScript frontend on Vercel.
- Integrated Neon PostgreSQL for persistent report storage,
  lead capture, AI budget tracking and rate limiting.
- Implemented draft recovery using sessionStorage.
- Configured production environment variables and CORS.
- Verified Gemini workload extraction and email delivery.
- Tested single and multiple workload optimization.
- Verified mobile responsiveness, theme switching,
  monthly/annual comparisons and PDF export.

### Testing
- Backend: 136 tests passed, 4 PostgreSQL integration
  tests skipped locally.
- Frontend: ESLint and production build passed.
- Verified live API connectivity and cloud report storage.

### What I learned
- Managing environment variables across deployment platforms.
- Configuring CORS between separately hosted applications.
- Using persistent cloud storage for application state.
- Debugging production API and email delivery issues.

### Challenges
- Resolved CORS errors between Vercel and Render.
- Investigated Gemini extraction failures.
- Resolved an email delivery issue during testing.

### Live deployment
- Frontend: https://cost-lens-ai.vercel.app/
- Backend: https://costlens-ai-backend.onrender.com/
- API documentation: https://costlens-ai-backend.onrender.com/docs

### Tomorrow
- Complete assignment documentation.
- Review remaining submission requirements.
- Conduct final performance and accessibility checks.
- Prepare the final submission.