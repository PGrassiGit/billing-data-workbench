from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ColumnProfile:
    name: str
    non_null_count: int
    null_count: int
    distinct_count: int


@dataclass(frozen=True)
class DatasetProfile:
    dataset: str
    row_count: int
    columns: list[ColumnProfile]


def profile_dataset(dataset: str, rows: list[dict[str, str]]) -> DatasetProfile:
    fieldnames = list(rows[0].keys()) if rows else []
    columns = []
    for field in fieldnames:
        values = [row.get(field, "") for row in rows]
        non_null = [value for value in values if value != ""]
        columns.append(
            ColumnProfile(
                name=field,
                non_null_count=len(non_null),
                null_count=len(values) - len(non_null),
                distinct_count=len(set(non_null)),
            )
        )
    return DatasetProfile(dataset=dataset, row_count=len(rows), columns=columns)


def profile_datasets(datasets: dict[str, list[dict[str, str]]]) -> list[DatasetProfile]:
    return [profile_dataset(dataset, rows) for dataset, rows in sorted(datasets.items())]
