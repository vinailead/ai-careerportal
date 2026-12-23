import httpx
from fastapi.testclient import TestClient

from backend.app import app
from backend.jobs_engine import discover_live_jobs


def test_provider_error_is_not_zero_results(monkeypatch):
    client = TestClient(app)
    def fail(self, *args, **kwargs):
        raise httpx.ReadTimeout("test")
    monkeypatch.setattr(httpx.Client, "get", fail)
    assert client.request("GET", "/api/jobs/live-search").status_code == 502


def test_empty_page(monkeypatch):
    monkeypatch.setattr(httpx.Client, "get", lambda *a, **k: httpx.Response(200, text=""))
    assert discover_live_jobs("AI", "All", "Agentic AI") == []


def test_observed_location_stable_id_and_missing_fields(monkeypatch):
    card = """<li><a href="https://example.org/jobs/abc?tracking=1"></a>
    <h3 class="base-search-card__title">AI Lead</h3>
    <h4 class="base-search-card__subtitle">Example</h4>
    <span class="job-search-card__location">Hyderabad, India</span></li>"""
    monkeypatch.setattr(httpx.Client, "get", lambda *a, **k: httpx.Response(200, text=card))
    job, = discover_live_jobs("AI", "All", "Agentic AI")
    assert job["location_bucket"] == "Hyderabad"
    assert job["posted_date"] is job["experience_range"] is job["salary_estimate"] is None
    assert job["id"] == discover_live_jobs("AI", "Hyderabad", "Agentic AI")[0]["id"]
    assert discover_live_jobs("AI", "Chennai", "Agentic AI") == []
