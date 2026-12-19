"""The full CLI report must use the same model decision as its preflight gate."""

from collections.abc import Callable
import importlib.util
import json
from pathlib import Path
from typing import Any, cast
from unittest.mock import patch

import pytest
from typer.testing import CliRunner

from azure_functions_doctor.cli import cli as app
from azure_functions_doctor.doctor import Doctor
from azure_functions_doctor.handlers import Rule
from azure_functions_doctor.handlers._helpers import _project_app_aliases

SitePackage = Callable[[str, dict[str, str]], None]


@pytest.mark.parametrize(
    ("source", "legacy", "model", "status"),
    [
        pytest.param(
            "from azure_functions_langgraph import LangGraphApp\n"
            "adapter = LangGraphApp()\napp = adapter.function_app\n",
            False,
            "v2",
            "pass",
            id="adapter-export",
        ),
        pytest.param(
            "from azure_functions_langgraph import LangGraphApp as Adapter\n"
            "adapter = Adapter()\napp = adapter.function_app\n",
            False,
            "v2",
            "pass",
            id="aliased-adapter-export",
        ),
        pytest.param(
            "import azure.functions as func\napp = func.FunctionApp()\n",
            False,
            "v2",
            "pass",
            id="sdk-without-decorators",
        ),
        pytest.param(
            "import azure.functions as func\napp = func.FunctionApp()\n"
            "@app.route(route='health')\ndef health(req): return 'ok'\n",
            False,
            "v2",
            "pass",
            id="ordinary-sdk",
        ),
        pytest.param(
            "from azure.functions import FunctionApp as FA, Blueprint as BP\n"
            "application = FA()\nroutes = BP()\n"
            "@routes.route(route='health')\ndef health(req): return 'ok'\n"
            "application.register_functions(routes)\napp = application\n",
            False,
            "v2",
            "pass",
            id="registered-aliased-blueprint",
        ),
        pytest.param("", True, "unsupported_v1", "fail", id="legacy"),
        pytest.param(
            "import azure.functions as func\napp = func.FunctionApp()\n",
            True,
            "mixed",
            "fail",
            id="mixed",
        ),
        pytest.param(
            "class LangGraphApp:\n    function_app = object()\n"
            "adapter = LangGraphApp()\napp = adapter.function_app\n",
            False,
            "unknown",
            "fail",
            id="unrelated-lookalike",
        ),
        pytest.param(
            "from shared import *\n@app.route(route='health')\ndef health(req): return 'ok'\n",
            False,
            "v2",
            "pass",
            id="decorator-on-unbound-app",
        ),
    ],
)
def test_full_json_model_rule_agrees_with_preflight(
    tmp_path: Path, source: str, legacy: bool, model: str, status: str
) -> None:
    # Given a project whose source must never be imported during discovery.
    (tmp_path / "function_app.py").write_text(
        "raise RuntimeError('application code must not execute')\n" + source,
        encoding="utf-8",
    )
    (tmp_path / "host.json").write_text('{"version": "2.0"}', encoding="utf-8")
    (tmp_path / "requirements.txt").write_text("azure-functions\n", encoding="utf-8")
    if legacy:
        (tmp_path / "function.json").write_text("{}", encoding="utf-8")

    # When the real CLI evaluates every rule.
    result = CliRunner().invoke(
        app, ["doctor", "--path", str(tmp_path), "--profile", "full", "--format", "json"]
    )

    # Then the report and rule agree, preserving the fail-fast boundary.
    report = json.loads(result.stdout)
    assert report["metadata"]["programming_model"] == model
    findings = [item for section in report["results"] for item in section["items"]]
    model_findings = [item for item in findings if item["rule_id"] == "check_programming_model_v2"]
    assert len(model_findings) == 1
    assert model_findings[0]["status"] == status
    assert model_findings[0]["severity"] == ("warning" if status == "pass" else "error")
    if status == "pass":
        assert len(findings) > 1
    else:
        assert result.exit_code == 1
        assert len(findings) == 1


def test_explicit_rule_with_model_id_keeps_its_condition(tmp_path: Path) -> None:
    (tmp_path / "function_app.py").write_text(
        "import azure.functions as func\napp = func.FunctionApp()\n", encoding="utf-8"
    )
    rule: Rule = {
        "id": "check_programming_model_v2",
        "type": "source_code_contains",
        "section": "custom",
        "required": True,
        "condition": {"keyword": "missing_custom_marker", "mode": "string"},
    }

    results = Doctor(str(tmp_path)).run_all_checks([rule])

    assert results[0]["items"][0]["status"] == "fail"


_IMPORTED_ROUTE = (
    "import langgraph\n"
    "from {module} import app\n\n"
    "@app.queue_trigger(arg_name='m', queue_name='q', connection='MISSING_CONN')\n"
    "def q(m): pass\n\n"
    "@app.route(route='hi', auth_level='anonymous')\n"
    "def hi(req): return 'ok'\n"
)


def _doctor_report(project: Path) -> dict[str, Any]:
    (project / "host.json").write_text('{"version": "2.0"}', encoding="utf-8")
    result = CliRunner().invoke(
        app, ["doctor", "--path", str(project), "--profile", "full", "--format", "json"]
    )
    return cast(dict[str, Any], json.loads(result.stdout))


def _flagged_other(report: dict[str, Any]) -> list[str]:
    return [
        item["rule_id"]
        for section in report["results"]
        for item in section["items"]
        if "other.py" in item["value"]
    ]


@pytest.mark.parametrize(
    "files",
    [
        pytest.param(
            {"__init__.py": "import azure.functions as func\napp = func.FunctionApp()\n"},
            id="installed-package-exports-functionapp",
        ),
        pytest.param(
            {
                "__init__.py": "from ._impl import app\n",
                "_impl.py": "import azure.functions as func\napp = func.Blueprint()\n",
            },
            id="installed-package-reexports-blueprint",
        ),
        pytest.param(
            {
                "__init__.py": "from .sub import app\n",
                "sub/__init__.py": "from azure_functions_langgraph import LangGraphApp\n"
                "adapter = LangGraphApp()\napp = adapter.function_app\n",
            },
            id="installed-package-adapter-export",
        ),
    ],
)
def test_app_imported_from_installed_package_still_counts(
    tmp_path: Path, site_package: SitePackage, files: dict[str, str]
) -> None:
    # Given an installed package whose source exports an application.
    site_package("fakeapppkg", files)
    (tmp_path / "other.py").write_text(
        _IMPORTED_ROUTE.format(module="fakeapppkg"), encoding="utf-8"
    )

    report = _doctor_report(tmp_path)

    # Then the project is v2 and the rules see its routes and bindings.
    assert report["metadata"]["programming_model"] == "v2"
    assert {"check_binding_connection_resolution", "check_langgraph_anonymous_auth"} <= set(
        _flagged_other(report)
    )


@pytest.mark.usefixtures("flasklike")
def test_app_imported_from_installed_module_without_app_is_excluded(tmp_path: Path) -> None:
    # Given a real function app plus a file whose `app` is an installed non-Azure submodule.
    (tmp_path / "function_app.py").write_text(
        "import azure.functions as func\napp = func.FunctionApp()\n", encoding="utf-8"
    )
    (tmp_path / "other.py").write_text(_IMPORTED_ROUTE.format(module="flasklike"), encoding="utf-8")

    report = _doctor_report(tmp_path)

    assert report["metadata"]["programming_model"] == "v2"
    assert _flagged_other(report) == []


@pytest.mark.usefixtures("flasklike")
def test_project_only_importing_a_non_azure_app_is_not_v2(tmp_path: Path) -> None:
    (tmp_path / "other.py").write_text(_IMPORTED_ROUTE.format(module="flasklike"), encoding="utf-8")

    report = _doctor_report(tmp_path)

    assert report["metadata"]["programming_model"] == "unknown"


def test_app_imported_from_unresolvable_module_keeps_legacy_behavior(tmp_path: Path) -> None:
    # Given a module Doctor cannot find (not installed in its environment).
    (tmp_path / "other.py").write_text(
        _IMPORTED_ROUTE.format(module="not_installed_anywhere_pkg"), encoding="utf-8"
    )

    report = _doctor_report(tmp_path)

    assert report["metadata"]["programming_model"] == "v2"
    assert "check_binding_connection_resolution" in _flagged_other(report)


def test_installed_package_source_is_never_executed(
    tmp_path: Path, site_package: SitePackage
) -> None:
    marker = tmp_path / "executed"
    site_package(
        "sideeffectpkg",
        {
            "__init__.py": f"open({str(marker)!r}, 'w').close()\n"
            "import azure.functions as func\napp = func.FunctionApp()\n"
        },
    )
    (tmp_path / "project").mkdir()
    (tmp_path / "project" / "other.py").write_text(
        _IMPORTED_ROUTE.format(module="sideeffectpkg"), encoding="utf-8"
    )

    report = _doctor_report(tmp_path / "project")

    assert report["metadata"]["programming_model"] == "v2"
    assert not marker.exists()


def test_installed_module_is_resolved_once_per_scan(
    tmp_path: Path, site_package: SitePackage
) -> None:
    site_package(
        "sharedpkg",
        {"__init__.py": "import azure.functions as func\napp = func.FunctionApp()\n"},
    )
    for index in range(5):
        (tmp_path / f"routes_{index}.py").write_text(
            _IMPORTED_ROUTE.format(module="sharedpkg"), encoding="utf-8"
        )
    real = importlib.util.find_spec
    looked_up: list[str] = []

    def counting(name: str, *args: Any) -> Any:
        looked_up.append(name)
        return real(name, *args)

    with patch.object(importlib.util, "find_spec", counting):
        aliases = _project_app_aliases(tmp_path)

    assert all("app" in names for names in aliases.values())
    assert looked_up.count("sharedpkg") == 1
