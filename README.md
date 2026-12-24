# AI Business Intelligence Agency

A student-built prototype combining an **AI Marketing Agency** with a **Sales & Revenue Analytics** dashboard. It demonstrates an eight-role marketing workflow, AI-assisted campaign planning with Groq, local task/report tracking, and a Python analytics API for CSV/Excel datasets.

> **Project status:** Working prototype. The campaign-generation feature is connected to Groq through a FastAPI backend hosted on Render. The eight roles are represented as specialist contributions in one coordinated AI campaign-generation request; they are not eight independently running autonomous agents. Dashboard task records are stored in the user's browser. Generated campaign materials are drafts and require human review.

## Live demo

- **Marketing dashboard:** https://muskan5298.github.io/ai-marketing-agency/
- **Backend health check:** https://ai-sales-revenue-api.onrender.com/api/health
- **AI connection status:** https://ai-sales-revenue-api.onrender.com/api/ai/status
- **Source code:** https://github.com/muskan5298/ai-marketing-agency

## Features

### AI Marketing Agency

The dashboard presents eight specialist roles:

1. **Chief of Staff** - coordinates priorities, maintains the local task board, and prepares action briefs.
2. **Market Research Analyst** - proposes audience and competitor research hypotheses and validation methods.
3. **Content Creator** - drafts social-media and campaign copy.
4. **SEO Specialist** - recommends keywords and metadata.
5. **Marketing Strategist** - develops campaign positioning and channel strategy.
6. **Performance Analyst** - defines KPIs and measurement methods.
7. **Campaign Builder** - creates a channel schedule and budget allocation.
8. **Technical Auditor** - reviews evidence, product claims, privacy, accessibility, and launch risks.

The **GlowCare Campaign Studio** sends a campaign brief to the Render API. The backend calls Groq using the secret `GROQ_API_KEY` stored in Render environment variables; the key is not stored in the browser or repository. The generated Markdown campaign pack includes strategy, audience assumptions, research hypotheses, captions, SEO recommendations, a schedule, KPIs, an evidence-based audit checklist, and prioritized next actions.

The campaign prompt instructs the model not to invent product properties, certifications, research findings, completed audits, or measured results. Unsupported product attributes must be marked for brand confirmation. Audit items must distinguish information verified from the brief from work that remains unverified. Campaign budget allocations should reconcile to the supplied budget.

Generated copy and recommendations are **AI drafts**, not verified market research or proof that real tasks, audits, advertising, or publishing have taken place. A human must validate product claims, legal requirements, platform policies, budget settings, and all campaign materials before launch.

The dashboard's task board and saved campaign/report counters are prototype/local records stored in the browser; they are not a cloud CRM or shared project database.

### Sales & Revenue Analytics

Upload a CSV, XLSX, or XLS dataset through the Python API to calculate:

- Total revenue, order count, and average order value
- Monthly revenue and month-over-month change when dates are available
- Top products and customer segments when matching columns are available
- Pipeline conversion when opportunity-stage data is available
- Profit totals when profit or cost data is supplied
- A simple next-month trend estimate when at least three dated months exist
- Data-quality counts for invalid revenue rows

The API does not guess missing columns. Forecasts are estimates, not guarantees. Amounts are displayed without assuming a currency; use one consistent currency in each uploaded dataset.

## Technology

- HTML, CSS, and JavaScript dashboard
- Python, FastAPI, Pandas, OpenPyXL, and HTTPX backend
- Groq chat-completions API for campaign generation
- GitHub Pages for the static dashboard
- Render for the Python API

## API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/health` | Check API health |
| GET | `/api/ai/status` | Check whether Groq is configured and show the selected model |
| POST | `/api/campaign/generate` | Generate a campaign pack from a campaign brief |
| POST | `/api/sales/analyze` | Analyze an uploaded CSV/Excel dataset |

The campaign-generation endpoint accepts a JSON brief with `brand`, `product`, `goal`, `audience`, `budget`, and `duration`.

## Run locally

### 1. Marketing dashboard

From the repository root:

```bash
python3 -m http.server 8000
```

Open `http://127.0.0.1:8000/employees/chief-of-staff/dashboard/`.

### 2. Backend API

Use Python 3.10 or newer:

```bash
python3 -m venv backend/.venv
source backend/.venv/bin/activate
pip install -r backend/requirements.txt
uvicorn backend.app:app --reload --host 127.0.0.1 --port 8001
```

API health check: `http://127.0.0.1:8001/api/health`.

For local AI campaign generation, set `GROQ_API_KEY` in your local environment before starting the API. Never commit the key to Git:

```bash
export GROQ_API_KEY="your_private_key"
```

In the dashboard's campaign studio, use `http://127.0.0.1:8001` as the API URL while testing locally.

### 3. Sales analytics dataset

A revenue column is required. The API recognizes aliases such as `revenue`, `sales`, `sales_amount`, `total`, `amount`, and `order_amount`.

Optional columns:

| Purpose | Examples |
|---|---|
| Date | `date`, `order_date`, `transaction_date` |
| Order ID | `order_id`, `transaction_id` |
| Product | `product`, `product_name`, `sku` |
| Customer | `customer_id`, `customer` |
| Segment | `segment`, `customer_segment` |
| Cost / profit | `cost`, `cogs`, `profit` |
| Sales pipeline | `pipeline_stage`, `deal_stage`, `status` |

Example CSV:

```csv
order_id,date,product,customer_segment,revenue,cost
1001,2026-01-05,Product A,New,120,70
1002,2026-01-18,Product B,Returning,180,90
1003,2026-02-07,Product A,New,150,80
1004,2026-02-20,Product C,Returning,210,110
1005,2026-03-03,Product B,New,230,120
```

## Deployment

### GitHub Pages dashboard

The GitHub Actions workflow in `.github/workflows/pages.yml` publishes `employees/chief-of-staff/dashboard` as the Pages site root. Therefore, the live dashboard URL is:

https://muskan5298.github.io/ai-marketing-agency/

### Render backend

The FastAPI backend is deployed as the Render service `ai-sales-revenue-api`.

Required Render environment variables:

- `GROQ_API_KEY` - private Groq API key. Store it only as a Render secret; never put it in Git or frontend JavaScript.
- `GROQ_MODEL` - optional model override. The application has a default model.
- `CORS_ORIGINS` - allowed dashboard origins; the repository default includes the GitHub Pages origin.

After deploying, check `/api/health` for service health and `/api/ai/status` for Groq configuration.

## Tests

From the repository root:

```bash
pip install -r backend/requirements.txt
python -m pytest backend/tests -q
```

The test suite checks metric calculations, column aliases, invalid data rows, the health endpoint, CSV upload behavior, and AI endpoint configuration behavior.

## Safety and limitations

- The application is a student prototype and does not provide production-grade user accounts, authentication, persistent shared task storage, or role-based access.
- The eight specialist roles are coordinated through a single AI campaign-generation call; they are not eight separate autonomous processes.
- The model can make mistakes. Generated market information, SEO suggestions, budgets, product statements, and audit recommendations must be checked by a human.
- Do not upload personal, confidential, or regulated customer data.
- Uploaded datasets are processed in memory; the API does not provide persistent analytics storage.
- The API enforces a 20 MB upload limit and accepts CSV and Excel files.
- The dashboard does not publish campaigns, send emails, or spend advertising money.
- The task board and dashboard records are local to the browser and are not synchronized to Google Sheets or a CRM.
- No automatic daily email workflow is configured.
- Keep API keys and credentials out of Git. The root `.gitignore` excludes `.env` and common credential files.

## Repository layout

```
backend/
  __init__.py
  app.py
  analysis.py
  requirements.txt
  tests/
employees/
  chief-of-staff/
    dashboard/
    reports/
    scripts/
.github/
  workflows/
    pages.yml
render.yaml
```

## License and attribution

See `LICENSE` and `TRADEMARKS.md` for the upstream project's license and attribution terms.
