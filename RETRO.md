# CostLens AI retrospective

## 1. The bug that took the most investigation

The least useful error I got all week was “UNKNOWN: unknown error, read”. Both the development server and production build stopped before showing any application code. I had just added the calculator interface, so I first needed to separate problems in the React changes from problems in the build tools.

ESLint finished successfully. I ran the TypeScript build separately with `npx tsc -b` and it also passed. Importing Vite directly still failed. That gave me a smaller reproduction that did not need a running API or even a rendered page. A Node module loading hook printed the failing path inside Rollup’s dist/native.js. Checking the dependency tree also showed that both the React and Tailwind plugins used the same Vite installation.

Windows Application Control had already blocked a native build dependency earlier in the week. I kept the Rollup WebAssembly override and verified the recovered installation with a full production build. The later read failure happened even with that override, so I cannot establish its underlying filesystem cause. The useful lesson was to test the compiler and bundler separately. A green type check still left a broken deployment path.

## 2. A decision I reversed

I started with SQLite for storing reports and tracking AI usage. It was convenient on my laptop. I could run the API, save a report, stop Python and open the same report after restarting. I could also query the file directly to check that a share request created a report without requiring a lead.

The deployment decision changed my definition of persistence. The free web service I selected did not provide a persistent local disk. Losing the file would break a link that a user had already received by email. Losing the usage ledger could also give the application a fresh spending allowance after a restart. That second failure mattered even if nobody cared about old links.

I kept SQLite for local development and moved deployed state to Neon PostgreSQL. I verified that publishing a synthetic report without entering contact details produced one report and zero leads in the cloud database. The compromise is extra deployment configuration and a network dependency on protected requests. I accept that cost because the API can decline a request when storage is unavailable instead of silently losing its safeguards.

## 3. How the intake prompt evolved

A representative reconstruction of the early customer-support test is “We use OpenAI GPT-6.2 Sol for 100,000 support chats per month. Each request uses 2,000 input and 500 output tokens. The repeated prefix is 60% and 20% can run in batches.” I retained the failure response and the extracted fields, but did not preserve the exact first input.

The early call returned HTTP 400. Once the script exposed the provider status, the important clue was that the response schema generated too many constraint states. Rewording the ticket description would have left the same schema in place. I simplified what I asked the provider to enforce and kept the detailed checks in Python.

The prompt now supplies catalog identifiers, treats the description as untrusted text and asks for null when information is missing. It also asks the model to identify fields it derived. If someone says “100k” the conversion is straightforward. Assuming that an omitted batch percentage means zero could change the recommendation. The review form gives the user a chance to resolve that difference. A later support-ticket test returned a complete row and highlighted the task for review.

## 4. How I used AI and checked its work

I used ChatGPT and Codex throughout the build for implementation suggestions, code generation, test cases, troubleshooting and documentation drafts. They helped with the React review flow, the PostgreSQL changes, the budget guard and the deployment checklist. I also used AI assistance to run browser checks and assemble a captioned demo from the resulting screenshots. Gemini has a separate role inside the product. It extracts fields from descriptions.

I checked suggestions against terminal output, the running application and database queries. For example, I received instructions to click “Import single project” on Vercel when the screen I had reached already showed frontend as the root and Vite as the preset. I pointed out that the button was absent and shared the current screen. That prevented me from going back through the wrong import flow.

I relied on deterministic tests for cost arithmetic. For the support example I could also check the $400 input and $500 output charges by hand. The business funnel in this repository is a set of assumptions. Conversations, conversion rates and actual savings require evidence from people using the product.

## 5. Self-assessment

- **Discipline — 8/10.** I split the work across daily commits and recorded time and blockers, although preserving the exact inputs from failed experiments would have made the log easier to audit.
- **Code quality — 8/10.** Separating intake, calculation and storage let me test failures without calling paid services, while supporting two database backends added paths that need integration coverage.
- **Design sense — 7/10.** The results screen gives monthly savings the most space and lets readers expand individual workloads, but the difference between an email rejection and a saved report could be clearer.
- **Problem-solving — 8/10.** I isolated a build failure with a small import test and resolved the production browser failure by checking the allowed origin, although the first intermittent extraction failure remains unexplained.
- **Product thinking — 7/10.** I kept manual input and a usable report available when external services failed, but I still need evidence that a team would act on the proposed savings after testing output quality.
