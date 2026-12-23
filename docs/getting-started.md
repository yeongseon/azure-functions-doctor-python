---
title: Diagnose and fix your first Azure Functions Python project
description: Install Azure Functions Doctor from PyPI, reproduce a missing host.json finding, fix it manually, and understand what a clean static scan does not prove.
---

# Getting Started

Install → create a deliberately broken project → diagnose → fix → rerun.
This is static project diagnosis, not a local Host run or an automatic runtime debugger.
No Azure subscription, Core Tools, emulator or project dependency installation is needed.

## 1) Prerequisites

Before following this walkthrough, confirm:

- Python `>=3.11,<3.15`
- A writable local directory (the steps below create the Python v2 project)

The commands below are for a POSIX shell. Use a fresh directory, then install
the published package into an isolated environment:

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install azure-functions-doctor==0.23.1
```

Re-verified December 10, 2026 in a fresh environment with **PyPI 0.23.1**,
Python **3.11.15**. An unpinned install from PyPI still selected 0.23.1;
GitHub's v0.23.2 release was not yet published on PyPI. The tool interpreter,
the analyzed target and Azure's supported versions are separate:
see [Supported Versions](supported_versions.md).

## 2) Project shape expected by the doctor

Azure Functions Doctor validates v2-style projects and expects signals such as:

- Decorator-based app code (for example `@app.route(...)`)
- `host.json` in project root
- `requirements.txt` in project root
- `azure-functions` listed in dependencies

!!! tip
    The tool can run on incomplete projects. Failing checks are the normal way it tells you what to fix.

From the directory containing `.venv`, create the sample directory:

```bash
mkdir doctor-first-run
```

Create `doctor-first-run/requirements.txt` containing:

```text
azure-functions
```

Create `doctor-first-run/function_app.py` containing:

```python
import azure.functions as func

app = func.FunctionApp()


@app.route(route="hello")
def hello(req: func.HttpRequest) -> func.HttpResponse:
    return func.HttpResponse("ok")
```

**Deliberately omit `host.json`.** Doctor reads this source; it does not import
or serve the app, so declaring `azure-functions` is enough for this exercise.

## 3) First run

Run against the incomplete directory:

```bash
azure-functions-doctor doctor --path doctor-first-run --profile minimal --target-python 3.12 --verbose
```

Actual output excerpt (the captured project was at
`/tmp/opencode/doctor-732-20261210/doctor-first-run`; your absolute path will differ;
terminal line wrapping is omitted):

```text
Project Structure
[✗] host.json: /tmp/opencode/doctor-732-20261210/doctor-first-run/host.json not found (fail)
    ↪ fix: Add host.json to configure the Azure Functions host runtime.
[✗] host.json version: host.json not found (fail)
    ↪ fix: Add or correct "version": "2.0" in host.json.
```

Use verbose mode to show fix hints:

```bash
azure-functions-doctor doctor --path doctor-first-run --profile minimal --target-python 3.12 --verbose
```

## 4) Understand output statuses

Item-level statuses:

- `pass`: check condition met
- `warn`: optional check failed
- `fail`: required check failed
- `skip`: rule suppressed or not applicable

Section-level status:

- Section is `fail` when any required check in that section fails
- Optional failures do not fail a section

Exit code semantics:

- Exit `0`: no required failures
- Exit `1`: one or more required failures

These are built-in defaults, not a rule for parsing every custom result.
Gate policy is independent of display severity; see [Diagnostics](diagnostics.md).

## 5) Example output walkthrough

Actual summary from that failed run:

```text
Doctor summary (to see all details, run azure-functions-doctor doctor -v):
  2 fails, 0 warnings, 4 passed
Exit code: 1
```

Map each failure to its rule ID and remediation with the JSON report
(`--format json`; the same run, abridged to the failing items):

```json
{"rule_id": "check_host_json", "status": "fail", "severity": "error",
 "hint": "Add host.json to configure the Azure Functions host runtime."}
{"rule_id": "check_host_json_version", "status": "fail", "severity": "error",
 "hint": "Add or correct \"version\": \"2.0\" in host.json."}
```

Rule pages live under [Rules](rules.md). SARIF carries the same IDs as `ruleId`
and the hint under `properties.hint`.

How to read this quickly:

1. Start at the summary line (`fails`, `warnings`, `passed`)
2. Fix all `fail` items first (required blockers)
3. Decide whether to address `warn` items now or later

## 6) Fix common failures

### Missing `requirements.txt`

Create the file:

```bash
touch requirements.txt
```

### Missing `azure-functions` declaration

Add dependency declaration:

```text
azure-functions
```

### Missing `host.json`

Create a minimal host config:

```json
{
  "version": "2.0"
}
```

Save that as `doctor-first-run/host.json` and rerun the same command:

```bash
azure-functions-doctor doctor --path doctor-first-run --profile minimal --target-python 3.12 --verbose
```

Actual clean-run excerpts:

```text
Project Structure
[✓] host.json: /tmp/opencode/doctor-732-20261210/doctor-first-run/host.json exists
[✓] host.json version: host.json version is "2.0"
```

```text
Doctor summary (to see all details, run azure-functions-doctor doctor -v):
  0 fails, 0 warnings, 6 passed
Exit code: 0
```

You fixed the missing host configuration. This does **not** prove the function
starts, dependencies install on Azure, bindings authenticate, or requests succeed.
Run your Host/application tests separately and use `deploy` for broader static risks.

### No active virtual environment

Create and activate one:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

### Programming model v2 check fails

Make sure your app uses decorator-based v2 style, as in the
[`function_app.py` example above](#2-project-shape-expected-by-the-doctor).

## 7) Use profiles intentionally

Run all built-in checks (default behavior):

```bash
azure-functions-doctor doctor
```

Run only required checks:

```bash
azure-functions-doctor doctor --profile minimal
```

Use `minimal` for strict pass/fail gating and low-noise CI.

See [Minimal Profile](minimal_profile.md) for exact rule coverage.

## 8) Machine-readable formats

JSON:

```bash
azure-functions-doctor doctor --format json --output doctor-report.json
```

SARIF:

```bash
azure-functions-doctor doctor --format sarif --output doctor.sarif
```

JUnit:

```bash
azure-functions-doctor doctor --format junit --output doctor-junit.xml
```

!!! note
    The current CLI supports `table`, `json`, `sarif`, and `junit` output formats.

For the broken project above, each of the three formats was written with exit
code `1` (the report is still produced). In CI, let the exit code gate the job
and upload the report as an artifact; see [CI Integration](examples/ci_integration.md).

## 9) Programmatic usage (Python)

Use the public API for custom tooling:

```python
from azure_functions_doctor.api import run_diagnostics


def count_required_failures(path: str) -> int:
    failures = 0
    for section in run_diagnostics(path=path, profile="full", rules_path=None):
        for item in section["items"]:
            if item["status"] == "fail":
                failures += 1
    return failures
```

See [API Reference](api.md) for detailed module docs.

## 10) Suggested first-week workflow

For teams adopting the doctor:

1. Run `azure-functions-doctor doctor` locally during development
2. Fix all required failures before PR creation
3. Add CI gate using `--profile minimal --format json`
4. Publish JSON/SARIF/JUnit artifacts for visibility
5. Periodically run full profile to capture optional quality signals

## 11) Where to go next

- [CLI Usage](usage.md) for complete flag reference
- [Rules](rules.md) for per-rule behavior and remediation
- [Diagnostics](diagnostics.md) for status mapping details
- [JSON Output Contract](json_output_contract.md) for parser-safe fields
- [Troubleshooting](troubleshooting.md) for operational issues

## 12) What Doctor cannot check

A clean report is static evidence only. Doctor does not import or run your code,
start the Functions Host, contact Azure, validate credentials or connection
strings, install dependencies, or invoke a function. It is not a replacement for
Core Tools (`func start`), `azd` provisioning/deployment, or your tests. See
[Doctor, Core Tools, or azd?](https://github.com/yeongseon/azure-functions-doctor-python#doctor-core-tools-or-azd)
and [how this compares to the official `azure-functions-skills` doctor](comparison.md).

### Static diagnostics or Azure runtime diagnostics?

| Symptom or question | Evidence to use | Next action |
| --- | --- | --- |
| Missing `host.json`, dependency declaration or unsupported declared target | Doctor's selected static rules | Follow the finding's hint, edit the project and rerun the same command. |
| Import, indexing or request failure while running locally | Functions Host output and application tests | Start the project with [Core Tools](https://learn.microsoft.com/azure/azure-functions/functions-develop-local) and reproduce the failing invocation. |
| Exceptions, failed requests or slow executions in an existing Azure app | Host/worker logs and execution telemetry | Follow Microsoft's [monitoring guide](https://learn.microsoft.com/azure/azure-functions/functions-monitoring) to investigate with Application Insights or Azure Monitor. Doctor does not retrieve this telemetry. |

The healthy result above means **the six selected checks passed**, not that
Azure executed the function successfully. This walkthrough made no Azure calls;
deployment, authentication, telemetry access and runtime execution were not verified.
