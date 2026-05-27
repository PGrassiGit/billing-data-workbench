from __future__ import annotations

import argparse
from pathlib import Path

from billing_data_workbench.processor import process_data


def validate_command(data_dir: Path, contracts_dir: Path, export_dir: Path | None = None) -> int:
    results, profiles, report = process_data(data_dir, contracts_dir, export_dir)
    print(report)
    return 1 if any(not result.passed for result in results) else 0


def main() -> None:
    parser = argparse.ArgumentParser(description="Billing data workbench")
    subparsers = parser.add_subparsers(dest="command", required=True)

    validate_parser = subparsers.add_parser("validate", help="Validate local billing datasets")
    validate_parser.add_argument("--data", default="examples/data")
    validate_parser.add_argument("--contracts", default="contracts")
    validate_parser.add_argument("--export", default=None)

    args = parser.parse_args()
    if args.command == "validate":
        raise SystemExit(
            validate_command(
                data_dir=Path(args.data),
                contracts_dir=Path(args.contracts),
                export_dir=Path(args.export) if args.export else None,
            )
        )


if __name__ == "__main__":
    main()
