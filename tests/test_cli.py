from pathlib import Path

from billing_data_workbench.cli import validate_command


def test_cli_validate_command_passes_sample_data(tmp_path: Path) -> None:
    exit_code = validate_command(Path("examples/data"), Path("contracts"), tmp_path / "exports")

    assert exit_code == 0
    assert (tmp_path / "exports" / "clean" / "customers.csv").exists()
