"""Step: Parse ArchiveInformation.xml and optionally export to CSV.

This step reads the ARM archive metadata XML from a path supplied in
``context.params["archive_xml_path"]``, parses it, and makes the
resulting dict available via ``StepResult.outputs["archive_data"]``.

If ``context.params["csv_output_path"]`` is set, the parsed data is
also written to CSV at that location.
"""

from __future__ import annotations

from pathlib import Path

from arm_automation import archive_parser
from arm_automation.step_runner import StepContext, StepResult, register_step


@register_step("parse_archive_info")
def run(context: StepContext) -> StepResult:
    """Execute the archive-parsing step."""
    xml_path = context.params.get("archive_xml_path")
    if not xml_path:
        return StepResult(
            success=False,
            message="Missing required param 'archive_xml_path'.",
        )

    path = Path(xml_path)
    data = archive_parser.parse(path)

    outputs: dict = {"archive_data": data}

    csv_dest = context.params.get("csv_output_path")
    if csv_dest:
        written = archive_parser.to_csv(data, Path(csv_dest))
        outputs["csv_path"] = str(written)

    return StepResult(
        success=True,
        message=f"Parsed {len(data)} fields from {path.name}.",
        outputs=outputs,
    )
