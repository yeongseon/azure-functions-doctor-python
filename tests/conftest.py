"""Shared fixtures."""

from collections.abc import Callable
import importlib

import pytest

SitePackage = Callable[[str, dict[str, str]], None]


@pytest.fixture
def site_package(
    tmp_path_factory: pytest.TempPathFactory, monkeypatch: pytest.MonkeyPatch
) -> SitePackage:
    """Create a fake installed package on ``sys.path`` (source only, never imported)."""
    site = tmp_path_factory.mktemp("site")
    monkeypatch.syspath_prepend(str(site))

    def make(name: str, files: dict[str, str]) -> None:
        for relative, text in files.items():
            target = site / name / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(text, encoding="utf-8")
        importlib.invalidate_caches()

    return make


@pytest.fixture
def flasklike(site_package: SitePackage) -> None:
    """Install a flask-like package: ``from flasklike import app`` binds a submodule."""
    site_package(
        "flasklike",
        {"__init__.py": "from .app import Flask\n", "app.py": "class Flask:\n    pass\n"},
    )
