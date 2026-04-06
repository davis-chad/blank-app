"""Lightweight Smartsheet REST API client.

This module wraps the Smartsheet REST API (v2.0) using ``requests``.
It deliberately avoids the official SDK to keep the dependency tree
small and to give full control over HTTP behaviour — important in
corporate environments with Zscaler TLS inspection.

The client is **schema-agnostic**: it does not hard-code column names
or IDs.  Callers pass column identifiers explicitly so the same client
works for any sheet layout.

Usage
-----
>>> from arm_automation.config import Config
>>> from arm_automation.smartsheet_client import SmartsheetClient
>>> cfg = Config.from_env()
>>> client = SmartsheetClient(cfg)
>>> sheet = client.get_sheet("1234567890")
>>> columns = client.list_columns("1234567890")
"""

from __future__ import annotations

import logging
from typing import Any

import requests

from arm_automation.config import Config

logger = logging.getLogger(__name__)

BASE_URL = "https://api.smartsheet.com/2.0"


class SmartsheetAPIError(Exception):
    """Raised when the Smartsheet API returns a non-success response."""

    def __init__(self, status_code: int, error_code: int, message: str) -> None:
        self.status_code = status_code
        self.error_code = error_code
        super().__init__(f"Smartsheet API error {error_code} (HTTP {status_code}): {message}")


class SmartsheetClient:
    """Thin REST client for the Smartsheet API."""

    def __init__(self, config: Config) -> None:
        self._session = requests.Session()
        self._session.headers.update(
            {
                "Authorization": f"Bearer {config.smartsheet_api_key}",
                "Content-Type": "application/json",
            }
        )
        self._session.verify = config.verify
        self._timeout = config.request_timeout

    def _request(self, method: str, path: str, **kwargs: Any) -> dict[str, Any]:
        """Issue an HTTP request and return the parsed JSON body."""
        url = f"{BASE_URL}{path}"
        kwargs.setdefault("timeout", self._timeout)
        resp = self._session.request(method, url, **kwargs)

        body: dict[str, Any] = resp.json()
        if resp.status_code >= 400:
            raise SmartsheetAPIError(
                status_code=resp.status_code,
                error_code=body.get("errorCode", 0),
                message=body.get("message", resp.text),
            )
        return body

    def get_sheet(self, sheet_id: str) -> dict[str, Any]:
        """Fetch the full sheet (columns + rows)."""
        return self._request("GET", f"/sheets/{sheet_id}")

    def list_columns(self, sheet_id: str) -> list[dict[str, Any]]:
        """Return the column definitions for a sheet."""
        body = self._request("GET", f"/sheets/{sheet_id}/columns")
        return body.get("data", [])

    def get_row(self, sheet_id: str, row_id: str) -> dict[str, Any]:
        """Fetch a single row by ID."""
        return self._request("GET", f"/sheets/{sheet_id}/rows/{row_id}")

    def update_row(
        self,
        sheet_id: str,
        row_id: str,
        cells: list[dict[str, Any]],
    ) -> dict[str, Any]:
        """Update specific cells on a row.

        Parameters
        ----------
        sheet_id:
            The sheet to update.
        row_id:
            The row to update.
        cells:
            A list of cell dicts, each containing at minimum
            ``columnId`` and ``value``.

        Returns
        -------
        dict
            The API response body.
        """
        payload = {"id": int(row_id), "cells": cells}
        return self._request(
            "PUT",
            f"/sheets/{sheet_id}/rows",
            json=[payload],
        )

    def add_rows(
        self,
        sheet_id: str,
        rows: list[dict[str, Any]],
    ) -> dict[str, Any]:
        """Add one or more rows to a sheet.

        Parameters
        ----------
        sheet_id:
            Target sheet.
        rows:
            Each dict should include ``toBottom`` (or ``toTop``) and
            ``cells`` — a list of ``{columnId, value}`` dicts.
        """
        return self._request("POST", f"/sheets/{sheet_id}/rows", json=rows)
