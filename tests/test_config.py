"""Tests for arm_automation.config."""

from __future__ import annotations

import os
from pathlib import Path

import pytest

from arm_automation.config import Config


class TestConfigFromEnv:
    """Config.from_env() reads environment variables correctly."""

    def test_minimal_valid_config(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("SMARTSHEET_API_KEY", "test-key-123")
        monkeypatch.delenv("REQUESTS_CA_BUNDLE", raising=False)
        monkeypatch.delenv("REQUEST_TIMEOUT", raising=False)

        cfg = Config.from_env()

        assert cfg.smartsheet_api_key == "test-key-123"
        assert cfg.ca_bundle_path is None
        assert cfg.request_timeout == 30
        assert cfg.verify is True

    def test_full_config(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("SMARTSHEET_API_KEY", "key-456")
        monkeypatch.setenv("REQUESTS_CA_BUNDLE", "/etc/ssl/custom-ca.pem")
        monkeypatch.setenv("REQUEST_TIMEOUT", "60")

        cfg = Config.from_env()

        assert cfg.smartsheet_api_key == "key-456"
        assert cfg.ca_bundle_path == Path("/etc/ssl/custom-ca.pem")
        assert cfg.request_timeout == 60
        assert cfg.verify == "/etc/ssl/custom-ca.pem"

    def test_missing_api_key_raises(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.delenv("SMARTSHEET_API_KEY", raising=False)

        with pytest.raises(EnvironmentError, match="SMARTSHEET_API_KEY"):
            Config.from_env()

    def test_empty_api_key_raises(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("SMARTSHEET_API_KEY", "")

        with pytest.raises(EnvironmentError, match="SMARTSHEET_API_KEY"):
            Config.from_env()

    def test_config_is_frozen(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("SMARTSHEET_API_KEY", "frozen-key")
        cfg = Config.from_env()

        with pytest.raises(AttributeError):
            cfg.smartsheet_api_key = "new-value"  # type: ignore[misc]
