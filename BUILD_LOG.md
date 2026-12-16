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