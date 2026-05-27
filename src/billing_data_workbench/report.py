from __future__ import annotations

from billing_data_workbench.profiler import DatasetProfile
from billing_data_workbench.validator import DatasetValidation


def render_markdown_report(results: list[DatasetValidation], profiles: list[DatasetProfile]) -> str:
    profile_map = {profile.dataset: profile for profile in profiles}
    lines = ["# Billing Data Workbench Report", ""]
    for result in results:
        profile = profile_map.get(result.dataset)
        status = "pass" if result.passed else "fail"
        lines.extend(
            [
                f"## {result.dataset}",
                "",
                f"- status: {status}",
                f"- rows read: {result.rows_read}",
                f"- issue count: {len(result.issues)}",
            ]
        )
        if profile:
            lines.append(f"- columns: {len(profile.columns)}")
        lines.append("")
        for issue in result.issues:
            lines.append(f"- row {issue.row_number}, {issue.field}: {issue.message}")
        if result.issues:
            lines.append("")
    return "\n".join(lines).rstrip() + "\n"
