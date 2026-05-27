from pathlib import Path

from billing_data_workbench.contracts import load_contracts
from billing_data_workbench.processor import process_data
from billing_data_workbench.profiler import profile_dataset
from billing_data_workbench.reader import read_csv
from billing_data_workbench.report import render_markdown_report
from billing_data_workbench.validator import validate_all


def test_read_csv_reads_sample_rows() -> None:
    rows = read_csv(Path("examples/data/customers.csv"))

    assert rows[0]["customer_id"] == "C001"


def test_profile_dataset_counts_nulls_and_distinct_values() -> None:
    profile = profile_dataset("customers", [{"id": "1", "country": "US"}, {"id": "2", "country": ""}])

    assert profile.row_count == 2
    assert profile.columns[1].null_count == 1


def test_validate_all_passes_sample_data() -> None:
    contracts = load_contracts(Path("contracts"))
    results, profiles, report = process_data(Path("examples/data"), Path("contracts"))

    assert len(results) == len(contracts)
    assert all(result.passed for result in results)
    assert "Billing Data Workbench Report" in report
    assert profiles[0].row_count > 0


def test_validate_all_reports_missing_reference() -> None:
    contracts = load_contracts(Path("contracts"))
    datasets = {
        "customers": [{"customer_id": "C001", "company_name": "Northwind", "country": "US", "created_at": "2026-01-01"}],
        "subscriptions": [
            {
                "subscription_id": "S999",
                "customer_id": "C999",
                "plan_id": "growth",
                "status": "active",
                "started_at": "2026-01-01",
            }
        ],
        "invoices": [],
        "usage_events": [],
    }

    results = validate_all(contracts, datasets)

    assert any(issue.message == "missing reference: customers.customer_id" for result in results for issue in result.issues)


def test_render_markdown_report_includes_issue_count() -> None:
    results, profiles, _ = process_data(Path("examples/data"), Path("contracts"))

    report = render_markdown_report(results, profiles)

    assert "issue count: 0" in report
