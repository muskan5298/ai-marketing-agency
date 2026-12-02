# Deployment

## Local backend

```bash
cd ai-employees
python3.12 -m venv backend/.venv
backend/.venv/bin/python -m pip install -r backend/requirements.txt
backend/.venv/bin/uvicorn backend.app:app --host 127.0.0.1 --port 8001
```

Keep `GROQ_API_KEY` out of frontend code and `.env.example` is the only environment template.

## Local dashboard

Serve the dashboard folder with a local static server:

```bash
cd employees/chief-of-staff/dashboard
python3 -m http.server 8000
```

Open `http://127.0.0.1:8000`, select Sales and Revenue Analytics, and set the backend URL to `http://127.0.0.1:8001`.

## Render backend

1. Push this repository to GitHub.
2. In Render, choose New, then Blueprint.
3. Select the repository and approve the `render.yaml` blueprint.
4. Set `GROQ_API_KEY` to a valid server-side key.
5. Set `CORS_ORIGINS` to the final GitHub Pages origin, for example `https://muskan5298.github.io`.
6. Deploy and verify `/api/health`.

Do not place `GROQ_API_KEY` in GitHub Pages, repository files, or dashboard JavaScript.

## GitHub Pages dashboard

The `Deploy dashboard to GitHub Pages` workflow publishes only `employees/chief-of-staff/dashboard`.

1. Open repository Settings.
2. Open Pages.
3. Set Source to GitHub Actions.
4. Run the workflow manually or push to `main`.
5. Open the generated Pages URL.
6. Select Sales and Revenue Analytics and enter the Render API URL.

No business data is stored by the static dashboard.
