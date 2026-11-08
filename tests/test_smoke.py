"""Smoke test so CI has something to run. Replace and extend as you build (see ROADMAP)."""

import bobbot


def test_package_imports() -> None:
    assert bobbot.__version__
