from fastapi.testclient import TestClient

from backend.app import app

client = TestClient(app)


def test_health_endpoint():
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_analyze_csv_upload():
    csv = (
        "order_id,date,product,customer_segment,revenue\n"
        "1,2026-01-01,Tea,New,100\n"
        "2,2026-02-01,Coffee,Returning,200\n"
        "3,2026-03-01,Tea,New,300\n"
    )
    response = client.post("/api/sales/analyze", files={"file": ("sales.csv", csv, "text/csv")})
    assert response.status_code == 200
    payload = response.json()
    assert payload["total_revenue"] == 600.0
    assert payload["total_orders"] == 3
    assert payload["forecast"]["available"] is True


def test_analyze_rejects_unsupported_file():
    response = client.post("/api/sales/analyze", files={"file": ("sales.txt", "hello", "text/plain")})
    assert response.status_code == 400


def test_github_pages_cors_preflight():
    response = client.options(
        "/api/sales/analyze",
        headers={
            "Origin": "https://muskan5298.github.io",
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "content-type",
        },
    )
    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "https://muskan5298.github.io"



def test_ai_status_reports_unconfigured(monkeypatch):
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    response = client.get("/api/ai/status")
    assert response.status_code == 200
    assert response.json()["configured"] is False


def test_campaign_generation_requires_server_key(monkeypatch):
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    response = client.post(
        "/api/campaign/generate",
        json={
            "brand": "GlowCare",
            "product": "Hydrating moisturiser",
            "goal": "Launch the product",
            "audience": "Young adults",
            "budget": "€1,000",
            "duration": "7 days",
        },
    )
    assert response.status_code == 503
    assert "GROQ_API_KEY" in response.json()["detail"]
