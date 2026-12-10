---
description: Static diagnostics for Azure Functions Python v2 projects. Find configuration issues before deployment, follow actionable fixes, and export CI reports.
---

# Azure Functions Doctor

Diagnose Azure Functions Python v2 project configuration before deployment.

`azure-functions-doctor` inspects project files, dependency declarations, target
configuration and local development tools. Findings explain what a selected
rule detected and what to change; table, JSON, SARIF and JUnit output support
local use and CI.

**Start here: [create a broken project, fix the finding, rerun clean](getting-started.md).**

Published-package result: missing `host.json` → **2 failures / exit 1**;
add `{"version": "2.0"}` → **6 passes / exit 0**. See the walkthrough for the
exact command, captured output and verification environment.

Doctor does not start the Functions Host, invoke your functions, or investigate
arbitrary exceptions in a running app. Keep Host tests and application tests:
a clean scan is evidence about the selected rules, not proof the app will run.
For a failing invocation in Azure, use
[runtime logs and telemetry instead](getting-started.md#static-diagnostics-or-azure-runtime-diagnostics).

## Why teams use it

- Catch missing baseline files (`host.json`, `requirements.txt`) early
- Verify runtime and dependency declarations before deployment
- Gate merges on required blockers while preserving optional guidance
- Export machine-readable diagnostics for CI and code-scanning systems

## Working example

Install and run in the current project:

```bash
python -m pip install azure-functions-doctor==0.23.1
azure-functions-doctor doctor --profile minimal --target-python 3.12 --verbose
```

Run required-only checks in CI:

```bash
azure-functions-doctor doctor --profile minimal --format json --output doctor.json
```

## What it checks

Choose a profile for the question you are asking:

| Need | Profile | Boundary |
| --- | --- | --- |
| Required project checks | `minimal` | Low-noise first run; not every deploy risk |
| Declared runtime, hosting and deploy risks | `deploy` | Reads configuration, not live Azure state |
| Developer environment | `development` | Checks the machine running Doctor |
| All built-in checks | `full` | Includes optional and integration guidance |

See [Profile Comparison](profile_comparison.md) for exact membership.

Built-in diagnostics currently include:

- Python version support
- v2 decorator programming model signal
- virtual environment presence
- Python executable path validity
- `requirements.txt` and `azure-functions` declaration
- `host.json` presence
- optional tooling, telemetry, extension, and cleanup checks

Reference: [Rule Inventory](rule_inventory.md)

## Output and gating model

Item statuses:

- `pass`
- `warn` (optional check failed)
- `fail` (required check failed)
- `skip` (suppressed or not applicable)

Exit code contract:

- `0` when required checks all pass
- `1` when any required check fails

This describes built-in defaults. Display severity and gate policy are separate;
handlers and trusted custom rules can override defaults. See
[Diagnostics](diagnostics.md) before deriving a gate from display counts.

## Feature highlights

- Declarative rules with schema validation
- Profile-based execution (`minimal`, `deploy`, `development`, `full`)
- Multiple output formats (`table`, `json`, `sarif`, `junit`)
- Custom rule file support via `--rules`
- Programmatic API for pipeline/tool integration

## CLI and API entry points

- CLI: `azure-functions-doctor doctor`
- API: `from azure_functions_doctor.api import run_diagnostics`

Programmatic example:

```python
from azure_functions_doctor.api import run_diagnostics


def has_required_failures(path: str) -> bool:
    for section in run_diagnostics(path=path, profile="minimal", rules_path=None):
        for item in section["items"]:
            if item["status"] == "fail":
                return True
    return False
```

## Documentation map

### Get started

- [Installation](installation.md)
- [Quickstart](getting-started.md)
- [Configuration](configuration.md)

### User guide

- [CLI Usage](usage.md)
- [Diagnostics](diagnostics.md)
- [Rules](rules.md)
- [Rule Inventory](rule_inventory.md)
- [Deploy-Risk Rule Pages](rules/check_python_runtime_lifecycle.md) — one page per runtime/deployment rule; error messages land on the rule
- [Minimal Profile](minimal_profile.md)
- [Profile Comparison](profile_comparison.md)
- [Runtime Hosting Matrix](runtime_hosting_matrix.md)
- [JSON Output Contract](json_output_contract.md)

### Examples

- [Basic Check](examples/basic_check.md)
- [CI Integration](examples/ci_integration.md)
- [Custom Rules](examples/custom_rules.md)

### Maintenance and policies

- [Supported Versions](supported_versions.md)
- [Semver Policy](semver_policy.md)
- [Comparison vs Official Skill](comparison.md)
- [Troubleshooting](troubleshooting.md)
- [FAQ](faq.md)
- [Contributing](contributing.md) — development, testing and maintainer policies
- [Handlers](handlers.md) — maintainer reference under Contributing → Maintainers

## Typical adoption path

1. Install package in your development environment
2. Run `azure-functions-doctor doctor` locally and fix required failures
3. Add CI job using `--profile minimal --format json`
4. Publish JSON/SARIF/JUnit artifacts for visibility
5. Add optional custom rules for organization-specific policy

## Notes on scope

!!! note
    Azure Functions Doctor targets the Python v2 decorator model.
    Legacy Python v1 (`function.json`-oriented) projects are out of scope.

## Need help?

Start with [Troubleshooting](troubleshooting.md), then review [FAQ](faq.md). If behavior looks incorrect, include command, version, and JSON output snippet when opening an issue.
