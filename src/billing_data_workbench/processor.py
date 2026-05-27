from __future__ import annotations

from pathlib import Path

from billing_data_workbench.contracts import load_contracts
from billing_data_workbench.profiler import profile_datasets
from billing_data_workbench.reader import read_datasets, write_csv
from billing_data_workbench.report import render_markdown_report
from billing_data_workbench.validator import DatasetValidation, validate_all


def split_clean_and_quarantine(
    datasets: dict[str, list[dict[str, str]]],
    results: list[DatasetValidation],
    output_dir: Path,
) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    issue_rows = {
        result.dataset: {issue.row_number for issue in result.issues}
        for result in results
    }
    for dataset, rows in datasets.items():
        if not rows:
            continue
        fieldnames = list(rows[0].keys())
        bad_rows = issue_rows.get(dataset, set())
        clean = [row for index, row in enumerate(rows, start=2) if index not in bad_rows]
        quarantine = [row for index, row in enumerate(rows, start=2) if index in bad_rows]
        write_csv(output_dir / "clean" / f"{dataset}.csv", clean, fieldnames)
        if quarantine:
            write_csv(output_dir / "quarantine" / f"{dataset}.csv", quarantine, fieldnames)


def process_data(data_dir: Path, contracts_dir: Path, export_dir: Path | None = None) -> tuple[list[DatasetValidation], list, str]:
    contracts = load_contracts(contracts_dir)
    datasets = read_datasets(data_dir)
    results = validate_all(contracts, datasets)
    profiles = profile_datasets(datasets)
    report = render_markdown_report(results, profiles)
    if export_dir:
        split_clean_and_quarantine(datasets, results, export_dir)
    return results, profiles, report
