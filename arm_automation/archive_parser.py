"""Parse Relativity ARM ``ArchiveInformation.xml`` files.

The parser extracts metadata from the XML produced during ARM archival
and returns the data as a Python ``dict`` so downstream step modules
can consume it directly.  An optional CSV export is also provided.

Design notes
------------
* Uses ``xml.etree.ElementTree`` (stdlib) — no ``lxml`` dependency.
* Accepts ``pathlib.Path`` (including UNC paths) for file I/O.
* The ``parse`` function returns a flat ``dict[str, str]`` keyed by
  XML element tag names.  Nested elements are flattened with a ``/``
  separator (e.g. ``DatabaseInfo/ServerName``).
"""

from __future__ import annotations

import csv
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import TextIO


def parse(source: Path | str) -> dict[str, str]:
    """Parse an ``ArchiveInformation.xml`` file into a flat dictionary.

    Parameters
    ----------
    source:
        Path to the XML file.  Accepts ``pathlib.Path`` (including UNC
        paths on Windows) or a plain string path.

    Returns
    -------
    dict[str, str]
        Flat mapping of element paths to their text content.  Elements
        with no text are omitted.

    Raises
    ------
    FileNotFoundError
        If *source* does not exist.
    xml.etree.ElementTree.ParseError
        If the file contains malformed XML.
    """
    path = Path(source)
    if not path.exists():
        raise FileNotFoundError(f"Archive XML not found: {path}")

    tree = ET.parse(path)
    root = tree.getroot()

    result: dict[str, str] = {}
    _flatten(root, "", result)
    return result


def _flatten(
    element: ET.Element,
    prefix: str,
    accumulator: dict[str, str],
) -> None:
    """Recursively flatten XML elements into *accumulator*."""
    tag = element.tag
    key = f"{prefix}/{tag}" if prefix else tag

    if element.text and element.text.strip():
        accumulator[key] = element.text.strip()

    for attr_name, attr_value in element.attrib.items():
        accumulator[f"{key}@{attr_name}"] = attr_value

    for child in element:
        _flatten(child, key, accumulator)


def to_csv(data: dict[str, str], dest: Path | str) -> Path:
    """Write parsed archive data to a CSV file.

    The CSV has two columns: ``Field`` and ``Value``.

    Parameters
    ----------
    data:
        The dictionary returned by :func:`parse`.
    dest:
        Output file path.

    Returns
    -------
    Path
        Resolved path to the written CSV.
    """
    dest_path = Path(dest)
    dest_path.parent.mkdir(parents=True, exist_ok=True)
    with dest_path.open("w", newline="", encoding="utf-8") as fh:
        _write_csv(data, fh)
    return dest_path.resolve()


def _write_csv(data: dict[str, str], stream: TextIO) -> None:
    """Write *data* as CSV rows to an open text stream."""
    writer = csv.DictWriter(stream, fieldnames=["Field", "Value"])
    writer.writeheader()
    for field_name, value in sorted(data.items()):
        writer.writerow({"Field": field_name, "Value": value})
