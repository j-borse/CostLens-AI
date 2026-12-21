# CostLens AI

CostLens AI helps engineering leads compare the cost of running the same AI workload on different models. Enter request volumes and token counts manually or review a draft extracted by Gemini, then compare model switches, caching, batching and routing before changing production traffic.

[Live calculator](https://cost-lens-ai.vercel.app/) · [42-second captioned demo](docs/demo.mp4) · [API explorer](https://costlens-ai-backend.onrender.com/docs) · [Test results](TESTS.md)

The video is a walkthrough assembled from the deployed application’s screens. Download the MP4 if your viewer does not play it inline.

## Try a support queue

Choose **Enter manually**. Use OpenAI GPT-6.2 Sol, 100,000 monthly requests, 2,000 input and 500 output tokens per request. Select Classification / extraction, Balanced, 60% repeated prefix and 20% batch eligible. Confirm the comparison.

At the catalog rates, 200 million input tokens cost $400 and 50 million output tokens cost $500. The recommended plan estimates $35.172 per month. The $864.828 difference rounds to $864.83 on screen. Multiplying before rounding gives $10,377.94 in estimated annual savings. Test the suggested model on real tickets before switching. Quality tiers are estimates.

![Start with a description or enter the workload manually](docs/home.png)

![Review the model, task, token counts and discount eligibility](docs/review.png)

![Monthly comparison and savings by source](docs/monthly.png)

[Alternative models](docs/options.png) · [Annual results](docs/annual.png) · [Mobile layout](docs/mobile.png)

## Quick start

Use Python 3.14 and Node 24 with npm. From a fresh checkout, open two terminals at the repository root. The following commands use Windows CMD.

```bat
cd backend
python -m venv venv
call venv\Scripts\activate.bat
python -m pip install -r requirements.txt
python -m pytest -q
python -m uvicorn main:app --reload --port 8000 --no-proxy-headers
```

On macOS or Linux, use `python3 -m venv venv` and `source venv/bin/activate` in place of the Windows environment commands.

```sh
cd frontend
npm ci
npm run lint
npm run build
npm run dev
```

Open [localhost:5173](http://localhost:5173) and [local Swagger](http://127.0.0.1:8000/docs). Manual comparison works without API credentials. The hosted backend may need a minute to start. The model catalog gets up to 90 seconds per attempt and one automatic retry for temporary failures. If the catalog fails to load, wait for [health](https://costlens-ai-backend.onrender.com/api/health) and retry.

## Configuration

Keep local secrets in backend/.env. Only the public API origin belongs in frontend/.env. Never commit either file.

| Name | Where | Purpose |
|---|---|---|
| VITE_API_BASE_URL | Frontend | API origin, locally http://127.0.0.1:8000 |
| FRONTEND_URL | Backend | Allowed browser origin, locally http://localhost:5173 |
| PUBLIC_API_URL | Backend | Public report origin. Defaults to RENDER_EXTERNAL_URL on Render |
| DATABASE_URL | Backend | PostgreSQL URI with TLS for deployment. Local development defaults to SQLite |
| GEMINI_API_KEY | Backend | Dedicated key for optional text intake |
| GEMINI_MODEL | Backend | gemini-3.5-flash-lite, the model with configured usage rates |
| AI_DAILY_BUDGET_USD | Backend | Positive rolling 24-hour application budget up to 5.00 |
| RESEND_API_KEY, REPORT_FROM | Backend | Optional delivery key and authorised sender. Use a verified domain for external recipients |

## Deployment

1. Create a Neon PostgreSQL database. On Render select the backend directory, build with `pip install -r requirements.txt` and start with `uvicorn main:app --host 0.0.0.0 --port $PORT --no-proxy-headers`. Set DATABASE_URL and the health path /api/health.
2. Import frontend as a standalone Vite project on Vercel. Use `npm run build`, output dist and set VITE_API_BASE_URL to the Render HTTPS origin. Rebuild after changing a Vite variable.
3. Set FRONTEND_URL to the production Vercel origin on Render and redeploy. Verify a manual comparison, then publish an anonymous test report. Check the database before adding AI or email keys. Review [deployment safeguards](backend/POSTGRES.md).
4. Anyone with a report URL can read model names, volumes and estimated savings. Keep confidential data out of example inputs. The public view omits contact details and custom workload names. A saved link remains usable if email delivery fails.

## Decisions

1. **Optional AI intake.** A language model saves typing but can infer fields incorrectly. The review step costs a click and lets users correct inputs before any arithmetic.
2. **Catalog snapshots.** Versioned prices make comparisons reproducible. They require manual maintenance when providers update their rates.
3. **Separate cost scenarios.** Comparing a model switch against routing avoids counting the same request twice. The search therefore excludes some more complex combinations.
4. **Stored report snapshots.** A shared estimate stays stable after price changes. Each new report needs storage and a retention policy.
5. **Database-backed limits.** Transaction locks protect the shared budget during concurrent calls. They can serialize bursts, a trade-off for avoiding another service.

## Further reading

[Architecture](ARCHITECTURE.md) · [Pricing](PRICING_SOURCES.md) · [Quality tiers](MODEL_TIERS.md) · [Prompts](PROMPTS.md) · [Build log](BUILD_LOG.md) · [Retrospective](RETRO.md)

[Customer outreach status](CUSTOMER_CONVERSATIONS.md) · [Go-to-market](GTM.md) · [Unit economics](UNIT_ECONOMICS.md) · [Landing copy](LANDING_COPY.md) · [Metrics](METRICS.md) · [Draft launch post](LAUNCH_POST.md)

## Optional commitment estimate

Expand a workload to see the original list-price commitment and an alternative in which the entire optimized bill qualifies for 20% off. In the example, that would save another $7.03 per month and leave $28.14 to pay. The main estimate excludes both scenarios. The catalog contains 20 provider-specific offers. If a draft contains a retired listing, select its current provider and model again before comparing.
