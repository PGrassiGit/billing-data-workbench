from pathlib import Path

from fastapi.testclient import TestClient

from billing_data_workbench import web


def test_dashboard_loads(tmp_path: Path) -> None:
    web.DB_PATH = tmp_path / "workbench.db"
    web.EXPORT_DIR = tmp_path / "exports"
    client = TestClient(web.app)

    response = client.get("/")

    assert response.status_code == 200
    assert "Billing Data Workbench" in response.text


def test_validate_creates_run_and_report(tmp_path: Path) -> None:
    web.DB_PATH = tmp_path / "workbench.db"
    web.EXPORT_DIR = tmp_path / "exports"
    client = TestClient(web.app)

    response = client.post("/validate", data={"source": "sample"}, follow_redirects=False)

    assert response.status_code == 303
    run_path = response.headers["location"]
    detail = client.get(run_path)
    assert "Run #1" in detail.text
    report = client.get(f"{run_path}/report")
    assert "Billing Data Workbench Report" in report.text


def test_upload_accepts_csv(tmp_path: Path) -> None:
    web.DB_PATH = tmp_path / "workbench.db"
    web.UPLOAD_DIR = tmp_path / "uploads"
    client = TestClient(web.app)

    response = client.post(
        "/upload",
        files={"files": ("customers.csv", "customer_id,company_name,country,created_at\nC001,Northwind,US,2026-01-01\n")},
        follow_redirects=False,
    )

    assert response.status_code == 303
    assert (tmp_path / "uploads" / "customers.csv").exists()
