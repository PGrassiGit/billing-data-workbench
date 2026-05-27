from __future__ import annotations

import os
import shutil
from pathlib import Path

from fastapi import FastAPI, File, Request, UploadFile
from fastapi.responses import PlainTextResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from billing_data_workbench.processor import process_data
from billing_data_workbench.storage import connect, get_run, init_db, list_runs, save_run


BASE_DIR = Path(__file__).resolve().parents[2]
PROJECT_DIR = Path.cwd()
TEMPLATES_DIR = BASE_DIR / "templates"
STATIC_DIR = BASE_DIR / "static"
CONTRACTS_DIR = PROJECT_DIR / "contracts"
EXAMPLE_DATA_DIR = PROJECT_DIR / "examples" / "data"
UPLOAD_DIR = PROJECT_DIR / os.getenv("WORKBENCH_UPLOAD_DIR", "uploads")
EXPORT_DIR = PROJECT_DIR / os.getenv("WORKBENCH_EXPORT_DIR", "exports")
DB_PATH = PROJECT_DIR / os.getenv("WORKBENCH_DB_PATH", "workbench.db")


app = FastAPI(title="Billing Data Workbench")
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
templates = Jinja2Templates(directory=TEMPLATES_DIR)


def db_connection():
    connection = connect(DB_PATH)
    init_db(connection)
    return connection


def dataset_summary(data_dir: Path) -> list[dict[str, str | int]]:
    if not data_dir.exists():
        return []
    return [
        {"name": path.stem, "file": path.name, "size": path.stat().st_size}
        for path in sorted(data_dir.glob("*.csv"))
    ]


def run_validation(data_dir: Path) -> int:
    export_dir = EXPORT_DIR / "latest"
    results, profiles, report = process_data(data_dir, CONTRACTS_DIR, export_dir)
    with db_connection() as connection:
        return save_run(connection, results, profiles, report)


@app.get("/")
def dashboard(request: Request):
    with db_connection() as connection:
        runs = list_runs(connection)[:5]
    return templates.TemplateResponse(
        request,
        "dashboard.html",
        {
            "runs": runs,
            "datasets": dataset_summary(EXAMPLE_DATA_DIR),
        },
    )


@app.get("/datasets")
def datasets(request: Request):
    return templates.TemplateResponse(
        request,
        "datasets.html",
        {
            "datasets": dataset_summary(EXAMPLE_DATA_DIR),
        },
    )


@app.post("/upload")
async def upload(files: list[UploadFile] = File(...)):
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    for item in files:
        if not item.filename or not item.filename.endswith(".csv"):
            continue
        target = UPLOAD_DIR / Path(item.filename).name
        with target.open("wb") as file:
            shutil.copyfileobj(item.file, file)
    return RedirectResponse("/datasets", status_code=303)


@app.post("/validate")
async def validate(source: str = "sample"):
    data_dir = UPLOAD_DIR if source == "upload" and UPLOAD_DIR.exists() else EXAMPLE_DATA_DIR
    run_id = run_validation(data_dir)
    return RedirectResponse(f"/runs/{run_id}", status_code=303)


@app.get("/runs")
def runs(request: Request):
    with db_connection() as connection:
        run_list = list_runs(connection)
    return templates.TemplateResponse(request, "runs.html", {"runs": run_list})


@app.get("/runs/{run_id}")
def run_detail(request: Request, run_id: int):
    with db_connection() as connection:
        run = get_run(connection, run_id)
    if not run:
        return PlainTextResponse("run not found", status_code=404)
    return templates.TemplateResponse(request, "run_detail.html", {"run": run})


@app.get("/runs/{run_id}/report")
def run_report(run_id: int):
    with db_connection() as connection:
        run = get_run(connection, run_id)
    if not run:
        return PlainTextResponse("run not found", status_code=404)
    return PlainTextResponse(
        run["report"],
        media_type="text/markdown",
        headers={"Content-Disposition": f'attachment; filename="billing-workbench-run-{run_id}.md"'},
    )
