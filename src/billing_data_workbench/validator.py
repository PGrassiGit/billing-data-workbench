from __future__ import annotations

from dataclasses import dataclass

from billing_data_workbench.contracts import DatasetContract, cast_value


@dataclass(frozen=True)
class ValidationIssue:
    dataset: str
    row_number: int
    field: str
    message: str


@dataclass(frozen=True)
class DatasetValidation:
    dataset: str
    rows_read: int
    issues: list[ValidationIssue]

    @property
    def passed(self) -> bool:
        return not self.issues


def validate_dataset(contract: DatasetContract, rows: list[dict[str, str]]) -> DatasetValidation:
    issues: list[ValidationIssue] = []
    seen_keys: set[tuple[str, ...]] = set()

    for row_number, row in enumerate(rows, start=2):
        for field in contract.fields:
            value = row.get(field.name, "")
            if field.required and value == "":
                issues.append(ValidationIssue(contract.dataset, row_number, field.name, "required value is missing"))
                continue
            if value:
                try:
                    cast_value(value, field.type)
                except ValueError:
                    issues.append(ValidationIssue(contract.dataset, row_number, field.name, f"expected {field.type}"))

        if contract.primary_key:
            key = tuple(row.get(field, "") for field in contract.primary_key)
            if key in seen_keys:
                issues.append(ValidationIssue(contract.dataset, row_number, ",".join(contract.primary_key), "duplicate key"))
            seen_keys.add(key)

    return DatasetValidation(contract.dataset, len(rows), issues)


def validate_references(
    contract: DatasetContract,
    rows: list[dict[str, str]],
    datasets: dict[str, list[dict[str, str]]],
) -> list[ValidationIssue]:
    issues: list[ValidationIssue] = []
    for field, target in contract.references.items():
        target_dataset, target_field = target.split(".", maxsplit=1)
        allowed = {row.get(target_field, "") for row in datasets.get(target_dataset, [])}
        for row_number, row in enumerate(rows, start=2):
            value = row.get(field, "")
            if value and value not in allowed:
                issues.append(ValidationIssue(contract.dataset, row_number, field, f"missing reference: {target}"))
    return issues


def validate_all(
    contracts: dict[str, DatasetContract],
    datasets: dict[str, list[dict[str, str]]],
) -> list[DatasetValidation]:
    results = []
    for dataset, contract in sorted(contracts.items()):
        rows = datasets.get(dataset, [])
        result = validate_dataset(contract, rows)
        reference_issues = validate_references(contract, rows, datasets)
        results.append(DatasetValidation(dataset, result.rows_read, [*result.issues, *reference_issues]))
    return results
