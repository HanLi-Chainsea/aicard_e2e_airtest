"""Pytest fixtures for AiCard notify E2E (Airtest, device-neutral).

Connection target resolution order:
  1. env AIRTEST_DEVICE (e.g. "Android:///emulator-5554" or "Android:///<serial>")
  2. env ANDROID_SERIAL (raw serial; wrapped to "Android:///<serial>")
  3. fallback: "Android:///"  (Airtest picks first available device)

Templates are resolved from ../assets/airtest/ (relative to this file).
Override threshold via env AIRTEST_THRESHOLD (default 0.7).
"""
from __future__ import annotations

import os
import time
from pathlib import Path
import pytest
from airtest.core.api import auto_setup, stop_app, start_app


HERE = Path(__file__).resolve().parent
TEMPLATES_DIR = (HERE / ".." / "assets" / "airtest").resolve()


def _resolve_device_uri() -> str:
    if os.getenv("AIRTEST_DEVICE"):
        return os.environ["AIRTEST_DEVICE"]
    serial = os.getenv("ANDROID_SERIAL")
    if serial:
        return f"Android:///{serial}"
    return "Android:///"


@pytest.fixture(scope="session")
def device_uri() -> str:
    return _resolve_device_uri()


@pytest.fixture(scope="session")
def threshold() -> float:
    return float(os.getenv("AIRTEST_THRESHOLD", "0.7"))


@pytest.fixture(scope="session", autouse=True)
def airtest_session(device_uri, threshold):
    """Connect device once per session; tune Template defaults."""
    from airtest.core.settings import Settings as ST
    ST.THRESHOLD = threshold
    ST.THRESHOLD_STRICT = max(threshold + 0.05, 0.75)
    ST.OPDELAY = 0.5      # delay between operations
    ST.FIND_TIMEOUT = 10  # seconds
    auto_setup(__file__, devices=[device_uri], project_root=str(HERE))
    yield
    # Optional teardown — leave app open for inspection


@pytest.fixture
def line_app():
    """Bring LINE app to foreground at test start; do not kill on teardown
    (kept warm so multiple tests can share login state)."""
    pkg = os.getenv("LINE_PACKAGE", "jp.naver.line.android")
    start_app(pkg)
    time.sleep(2)
    yield pkg
    # No stop_app — keeps LINE warm for next test


@pytest.fixture
def templates_dir() -> Path:
    return TEMPLATES_DIR
