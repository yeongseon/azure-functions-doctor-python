"""Keep the documented offline Blueprint CLI walkthrough reproducible."""

import json
from pathlib import Path

from typer.testing import CliRunner

from azure_functions_doctor.cli import cli

ROOT = Path(__file__).resolve().parents[1]


def test_blueprint_offline_walkthrough(tmp_path: Path) -> None:
    report = tmp_path / "blueprint-report.json"
    result = CliRunner().invoke(
        cli,
        [
            "doctor",
            "--path",
            str(ROOT / "examples" / "v2" / "blueprint"),
            "--profile",
            "deploy",
            "--format",
            "json",
            "--output",
            str(report),
        ],
    )
    assert result.exit_code == 0, result.output
    payload = json.loads(report.read_text(encoding="utf-8"))
    assert payload["metadata"]["programming_model"] == "v2"
    items = {item["rule_id"]: item for section in payload["results"] for item in section["items"]}
    expected = {
        "check_programming_model_v2": "Python v2 programming model detected (static analysis)",
        "check_blueprint_registration": "All detected Blueprint aliases are registered",
    }
    for rule, value in expected.items():
        assert items[rule]["status"] == "pass"
        assert items[rule]["value"] == value
