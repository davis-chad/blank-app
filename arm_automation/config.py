"""Centralised configuration loaded from environment variables.

All secrets (API keys, tokens) are read from the environment — never
hard-coded.  The module also handles the Zscaler/corporate-proxy
pattern of supplying a custom CA bundle for ``requests``.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional


@dataclass(frozen=True)
class Config:
    """Immutable application configuration sourced from environment variables."""

    smartsheet_api_key: str = field(repr=False)
    ca_bundle_path: Optional[Path] = None
    request_timeout: int = 30

    @classmethod
    def from_env(cls) -> "Config":
        """Build a ``Config`` from environment variables.

        Required
        --------
        SMARTSHEET_API_KEY : str
            Bearer token for the Smartsheet API.

        Optional
        --------
        REQUESTS_CA_BUNDLE : str
            Path to a custom CA bundle file.  When present, all
            ``requests`` calls should use ``verify=<this path>``.
        REQUEST_TIMEOUT : str
            Timeout in seconds for HTTP requests (default 30).

        Raises
        ------
        EnvironmentError
            If a required variable is missing.
        """
        api_key = os.environ.get("SMARTSHEET_API_KEY", "")
        if not api_key:
            raise EnvironmentError(
                "SMARTSHEET_API_KEY environment variable is required but not set."
            )

        ca_bundle_raw = os.environ.get("REQUESTS_CA_BUNDLE")
        ca_bundle_path = Path(ca_bundle_raw) if ca_bundle_raw else None

        timeout = int(os.environ.get("REQUEST_TIMEOUT", "30"))

        return cls(
            smartsheet_api_key=api_key,
            ca_bundle_path=ca_bundle_path,
            request_timeout=timeout,
        )

    @property
    def verify(self) -> str | bool:
        """Return the value suitable for ``requests.get(..., verify=...)``."""
        if self.ca_bundle_path is not None:
            return str(self.ca_bundle_path)
        return True
