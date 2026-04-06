"""Tests for the parse_archive_info step module."""

from __future__ import annotations

from pathlib import Path

import pytest

from arm_automation.step_runner import StepContext, run_step

import arm_automation.steps  # noqa: F401 — triggers step registration

FIXTURES_DIR = Path(__file__).parent / "fixtures"
SAMPLE_XML = FIXTURES_DIR / "ArchiveInformation.xml"


class TestParseArchiveInfoStep:

    def test_success(self) -> None:
        ctx = StepContext(params={"archive_xml_path": str(SAMPLE_XML)})
        result = run_step("parse_archive_info", ctx)

        assert result.success is True
        assert "archive_data" in result.outputs
        assert result.outputs["archive_data"]["ArchiveInformation/WorkspaceName"] == "Acme Corp Review"

    def test_missing_param(self) -> None:
        ctx = StepContext(params={})
        result = run_step("parse_archive_info", ctx)

        assert result.success is False
        assert "archive_xml_path" in result.message

    def test_csv_export(self, tmp_path: Path) -> None:
        csv_out = tmp_path / "archive.csv"
        ctx = StepContext(
            params={
                "archive_xml_path": str(SAMPLE_XML),
                "csv_output_path": str(csv_out),
            }
        )
        result = run_step("parse_archive_info", ctx)

        assert result.success is True
        assert "csv_path" in result.outputs
        assert Path(result.outputs["csv_path"]).exists()

    def test_nonexistent_xml(self, tmp_path: Path) -> None:
        ctx = StepContext(
            params={"archive_xml_path": str(tmp_path / "ghost.xml")}
        )
        result = run_step("parse_archive_info", ctx)

        assert result.success is False
        assert "Archive XML not found" in result.message
