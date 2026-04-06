"""Tests for arm_automation.archive_parser."""

from __future__ import annotations

import csv
from pathlib import Path

import pytest

from arm_automation import archive_parser

FIXTURES_DIR = Path(__file__).parent / "fixtures"
SAMPLE_XML = FIXTURES_DIR / "ArchiveInformation.xml"


class TestParse:
    """archive_parser.parse() extracts fields correctly."""

    def test_returns_dict(self) -> None:
        result = archive_parser.parse(SAMPLE_XML)
        assert isinstance(result, dict)

    def test_top_level_fields(self) -> None:
        data = archive_parser.parse(SAMPLE_XML)
        assert data["ArchiveInformation/WorkspaceName"] == "Acme Corp Review"
        assert data["ArchiveInformation/WorkspaceArtifactId"] == "1017893"
        assert data["ArchiveInformation/ArmVersion"] == "12.3.45.6"

    def test_nested_fields(self) -> None:
        data = archive_parser.parse(SAMPLE_XML)
        assert data["ArchiveInformation/DatabaseInfo/ServerName"] == "SQL-PROD-01"
        assert data["ArchiveInformation/DatabaseInfo/DatabaseName"] == "EDDS1017893"

    def test_unc_path_preserved(self) -> None:
        data = archive_parser.parse(SAMPLE_XML)
        assert (
            data["ArchiveInformation/FileRepository/Path"]
            == r"\\fileserver\ARM\Acme_Corp_Review"
        )

    def test_attributes_extracted(self) -> None:
        data = archive_parser.parse(SAMPLE_XML)
        assert data["ArchiveInformation/Options@MigrateImages"] == "true"
        assert data["ArchiveInformation/Options@MigrateNatives"] == "true"
        assert data["ArchiveInformation/Options@MigrateProductions"] == "false"

    def test_file_not_found(self, tmp_path: Path) -> None:
        with pytest.raises(FileNotFoundError, match="Archive XML not found"):
            archive_parser.parse(tmp_path / "nonexistent.xml")

    def test_malformed_xml(self, tmp_path: Path) -> None:
        bad_xml = tmp_path / "bad.xml"
        bad_xml.write_text("<root><unclosed>", encoding="utf-8")
        with pytest.raises(Exception):
            archive_parser.parse(bad_xml)

    def test_accepts_string_path(self) -> None:
        data = archive_parser.parse(str(SAMPLE_XML))
        assert "ArchiveInformation/WorkspaceName" in data


class TestToCsv:
    """archive_parser.to_csv() writes correct CSV output."""

    def test_creates_csv_file(self, tmp_path: Path) -> None:
        data = archive_parser.parse(SAMPLE_XML)
        out = tmp_path / "output.csv"
        result = archive_parser.to_csv(data, out)

        assert result.exists()
        assert result.suffix == ".csv"

    def test_csv_has_correct_headers(self, tmp_path: Path) -> None:
        data = archive_parser.parse(SAMPLE_XML)
        out = tmp_path / "output.csv"
        archive_parser.to_csv(data, out)

        with out.open(encoding="utf-8") as fh:
            reader = csv.DictReader(fh)
            assert reader.fieldnames == ["Field", "Value"]

    def test_csv_row_count_matches_data(self, tmp_path: Path) -> None:
        data = archive_parser.parse(SAMPLE_XML)
        out = tmp_path / "output.csv"
        archive_parser.to_csv(data, out)

        with out.open(encoding="utf-8") as fh:
            reader = csv.DictReader(fh)
            rows = list(reader)
        assert len(rows) == len(data)

    def test_csv_content_matches_data(self, tmp_path: Path) -> None:
        data = archive_parser.parse(SAMPLE_XML)
        out = tmp_path / "output.csv"
        archive_parser.to_csv(data, out)

        with out.open(encoding="utf-8") as fh:
            reader = csv.DictReader(fh)
            csv_dict = {row["Field"]: row["Value"] for row in reader}

        for key, value in data.items():
            assert csv_dict[key] == value

    def test_creates_parent_directories(self, tmp_path: Path) -> None:
        data = {"key": "value"}
        out = tmp_path / "sub" / "dir" / "output.csv"
        result = archive_parser.to_csv(data, out)
        assert result.exists()
