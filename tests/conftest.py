"""Pytest configuration: make the ``scripts`` directory importable as a module path."""

import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

import pytest


@pytest.fixture(autouse=True)
def _no_shared_proxy_file(monkeypatch):
    """GitHub sets RUNNER_TEMP for test runs too - keep tests from sharing proxies through it."""
    monkeypatch.delenv("RUNNER_TEMP", raising=False)
