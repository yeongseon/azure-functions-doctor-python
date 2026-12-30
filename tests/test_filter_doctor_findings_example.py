"""Verify the read-only JSON filtering example against emitted reports."""

import json
from pathlib import Path
import subprocess
import sys

import jsonschema
import pytest
from typer.testing import CliRunner

from azure_functions_doctor.cli import cli

ROOT = Path(__file__).resolve().parent.parent
FILTER = ROOT / "examples" / "github-actions" / "filter_doctor_findings.py"
SCHEMA = ROOT / "src" / "azure_functions_doctor" / "schemas" / "output-contract-2.0.schema.json"


@pytest.mark.parametrize(
    ("example", "exit_code"),
    [("http-trigger", 0), ("broken-missing-host-json", 1)],
)
def test_filter_selects_findings_without_changing_report_or_gate(
    example: str, exit_code: int, tmp_path: Path
) -> None:
    report = tmp_path / "doctor.json"
    args = [
        "doctor",
        "--path",
        str(ROOT / "examples" / "v2" / example),
        "--profile",
        "minimal",
        "--format",
        "json",
        "--output",
        str(report),
    ]
    result = CliRunner().invoke(cli, args)
    assert result.exit_code == exit_code, result.output
    original = report.read_bytes()
    payload = json.loads(original)
    jsonschema.validate(payload, json.loads(SCHEMA.read_text(encoding="utf-8")))

    filtered = subprocess.run(
        [sys.executable, str(FILTER), str(report), "check_host_json"],
        capture_output=True,
        text=True,
        check=True,
    )
    rows = json.loads(filtered.stdout)
    if exit_code:
        assert len(rows) == 1
        assert rows[0]["rule_id"] == "check_host_json"
        assert rows[0]["status"] == "fail"
        assert rows[0]["category"] == "project_structure"
        # Another required failure remains in the original report.
        assert (
            sum(
                item["status"] == "fail"
                for section in payload["results"]
                for item in section["items"]
            )
            == 2
        )
    else:
        assert rows == []
    assert report.read_bytes() == original

    if exit_code:
        # A schema-valid synthetic warning tests the display status independently
        # of the environment-dependent warnings of a real scan.
        for section in payload["results"]:
            for item in section["items"]:
                if item["rule_id"] == "check_host_json":
                    item["status"] = "warn"
                    item["severity"] = "warning"
        jsonschema.validate(payload, json.loads(SCHEMA.read_text(encoding="utf-8")))
        warning_report = tmp_path / "warning.json"
        warning_report.write_text(json.dumps(payload), encoding="utf-8")
        mixed = subprocess.run(
            [
                sys.executable,
                str(FILTER),
                str(warning_report),
                "check_host_json",
                "check_host_json_version",
            ],
            capture_output=True,
            text=True,
            check=True,
        )
        assert {(row["rule_id"], row["status"]) for row in json.loads(mixed.stdout)} == {
            ("check_host_json", "warn"),
            ("check_host_json_version", "fail"),
        }

    # An unmatched ID is an empty display, not a green validation result.
    unmatched = subprocess.run(
        [sys.executable, str(FILTER), str(report), "not_a_matching_rule"],
        capture_output=True,
        text=True,
        check=True,
    )
    assert json.loads(unmatched.stdout) == []
    assert report.read_bytes() == original
