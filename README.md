# AI Business Intelligence Agency

A student-built prototype combining an **AI Marketing Agency** with a **Sales & Revenue Analytics** dashboard. It demonstrates a multi-role agency workflow, local task/report tracking, and a CSV/Excel analytics API.

> **Project status:** Prototype. The marketing dashboard is published with GitHub Pages. The sales analytics API must be deployed separately before the online upload feature can be used. Dashboard tasks and reports are sample/local records. Outputs are drafts; human review is required.

## Live demo

- **Dashboard:** https://muskan5298.github.io/ai-marketing-agency/employees/chief-of-staff/dashboard/
- **Source code:** https://github.com/muskan5298/ai-marketing-agency

## Features

### Marketing department

The dashboard presents eight roles:

1. Chief of Staff : coordinates work and reviews the agency brief.
2. Market Research Analyst : audience and competitor research.
3. Content Creator : social and blog content drafts.
4. SEO Specialist : keyword and metadata recommendations.
5. Marketing Strategist : campaign strategy and channel direction.
6. Performance Analyst : KPI and ROI review.
7. Campaign Builder : channel plans and creative briefs.
8. Technical Auditor : report completeness and accessibility checks.

The dashboard reads its display data from `employees/chief-of-staff/dashboard/data.json`. Local task records are stored in `employees/chief-of-staff/task-log.json`; Markdown reports are stored in `employees/chief-of-staff/reports/`.

### Sales & Revenue Analytics department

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
- Python, FastAPI, Pandas, and OpenPyXL analytics API
- GitHub Pages for the static dashboard
- Render blueprint in `render.yaml` for the separate API service

## Run locally

### 1. Marketing dashboard

From the repository root:

```bash
python3 -m http.server 8000
```

Open `http://127.0.0.1:8000/employees/chief-of-staff/dashboard/`.

### 2. Sales analytics API

Use Python 3.10 or newer:

```bash
python3 -m venv backend/.venv
source backend/.venv/bin/activate
pip install -r backend/requirements.txt
uvicorn backend.app:app --reload --host 127.0.0.1 --port 8001
```

API health check: `http://127.0.0.1:8001/api/health`.

In the dashboard's Sales & Revenue Analytics tab, set Backend URL to `http://127.0.0.1:8001`, select a CSV or Excel file, and choose **Analyze dataset**.

### 3. Expected dataset columns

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

## Deploy the sales API on Render

The repository includes a Render blueprint at `render.yaml`.

1. Sign in to Render and create a new Blueprint from this GitHub repository.
2. Confirm the service named `ai-sales-revenue-api` and deploy it.
3. Wait for the deployment to finish.
4. Open `https://YOUR-SERVICE.onrender.com/api/health` and confirm it returns a healthy status.
5. Open the published dashboard, select **Sales & Revenue Analytics**, and paste `https://YOUR-SERVICE.onrender.com` into the Backend URL field.
6. Upload a small test CSV and verify the calculated results.

The CORS allowlist is configured for the GitHub Pages origin. If you host the dashboard elsewhere, update `CORS_ORIGINS` in Render.

**Important:** GitHub Pages hosts only the static dashboard. It does not host the Python API. The API is not live until you deploy it to a backend host.

## Tests

From the repository root:

```bash
pip install -r backend/requirements.txt
python -m pytest backend/tests -q
```

The test suite checks metric calculations, column aliases, invalid data rows, the health endpoint, and CSV upload behavior.

## Safety and limitations

- Uploaded datasets are processed in memory; this prototype does not provide user accounts, persistent storage, or role-based access.
- Do not upload personal, confidential, or regulated customer data.
- The API enforces a 20 MB upload limit and accepts CSV and Excel files.
- The dashboard does not publish campaigns, send emails, or spend advertising money.
- The marketing dashboard's task and report cards are prototype records, not a live CRM or Google Sheets integration.
- No automatic daily email workflow is configured in this repository.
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

## License

See [LICENSE](LICENSE) and [TRADEMARKS.md](TRADEMARKS.md) for the upstream project's license and attribution terms.
