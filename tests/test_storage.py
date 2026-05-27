from pathlib import Path

from billing_data_workbench.processor import process_data
from billing_data_workbench.storage import connect, get_run, init_db, list_runs, save_run


def test_storage_saves_and_reads_run(tmp_path: Path) -> None:
    results, profiles, report = process_data(Path("examples/data"), Path("contracts"))

    connection = connect(tmp_path / "runs.db")
    init_db(connection)
    run_id = save_run(connection, results, profiles, report)

    run = get_run(connection, run_id)
    runs = list_runs(connection)

    assert run is not None
    assert run["status"] == "pass"
    assert runs[0]["run_id"] == run_id
