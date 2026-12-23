# Architecture

This document explains how `azure-functions-doctor` is structured internally and why key design choices support deterministic, actionable diagnostics.

## Design Objectives

The package is intentionally focused:

- Keep diagnostics rule-driven and data-defined (JSON rule assets, not hardcoded checks).
- Preserve exit-code-based CI integration as a first-class concern.
- Add invocation context without requiring heavy runtime dependencies.
- Stay dependency-light and operationally predictable.

## High-Level Components

Core modules and responsibilities:

- `__init__.py`: public exports and version string.
- `cli.py`: Typer-based CLI entrypoint; maps flags to `Doctor` options.
- `doctor.py`: `Doctor` runner — loads rules, executes handlers, aggregates results.
- `handlers/` package: `Rule` type and shared helpers (`_helpers.py`), plus `generic_handler` and type-based rule dispatch via `HandlerRegistry` (`registry.py`) over per-domain implementation modules (`generic`, `dependencies`, `runtime`, `monitoring`, `deployment`, `bindings`, `project`, `durable`, `integrations`).
- `handlers/_helpers.py`: project file traversal (`iter_project_files`, default and configured exclusions) and `load_doctor_config`, which reads the optional `[tool.azure-functions-doctor]` table (`ignore`, `exclude`) from `pyproject.toml`. There is no separate `config.py` module.
- `inspection.py`: bounded regular-file reads (no symlinks, devices or FIFOs; at most 4 MiB; binary content refused) used by static inspection.
- `source_cache.py`, `inspection_gaps.py`: per-run AST reuse, and a record of references the scan could not follow, which surfaces as an `inspection_incomplete` warning.
- `requirements_inspection.py`, `requirements_directives.py`: offline `requirements.txt` traversal with work budgets.
- `deploy_config.py`: reads bicep/ARM files and `local.settings.json` already in the project to resolve the target hosting plan, runtime and app settings, recording where each value came from.
- `target_resolver.py`: resolves runtime values (Python version, Core Tools version) for version-comparison checks.
- `process_inspection.py`: bounded capture of installed-tool metadata (`func --version`); it never runs project commands.
- `compatibility.py`, `profiles.py`, `safe_output.py`: version-controlled compatibility catalog, profile membership, and escaping of values echoed in findings.
- `logging_config.py`: internal logging setup.
- `schemas/`: JSON schema definitions for rule assets.
- `assets/`: built-in rule inventory (e.g. `rules/v2.json`).

## Public API Boundary

Public symbols intentionally kept small:

- `Doctor`
- `__version__`
- `run_diagnostics()` (from `api.py` — programmatic entrypoint)

CLI is the primary consumer. Python import use is for programmatic embedding only.

## Module Boundaries

```mermaid
flowchart TD
    CLI["cli.py<br/>Typer CLI"]
    DOC["doctor.py<br/>Doctor runner"]
    HDLR["handlers/<br/>Rule dispatch + generic_handler"]
    TR["target_resolver.py<br/>Version resolution"]
    RULES[("assets/<br/>Rule inventory")]
    SCHEMAS[("schemas/<br/>JSON schemas")]
    LOG["logging_config.py<br/>Internal logging"]

    CLI --> DOC
    DOC --> HDLR
    DOC --> RULES
    DOC --> SCHEMAS
    HDLR --> TR
    CLI --> LOG
    DOC --> LOG
```

## Static Evidence Flow

Doctor builds its findings from files it reads, not from running the app.
Evidence moves in one direction:

```mermaid
flowchart TD
    FILES["Project files<br/>function_app.py, host.json, requirements.txt,<br/>pyproject.toml, local.settings.json, bicep/ARM"]
    SCAN["Bounded static scanner<br/>iter_project_files + inspection.py"]
    INSP["Project inspection<br/>programming model, doctor config,<br/>target config (deploy_config.py)"]
    REG["Rule registry<br/>assets/rules/v2.json + HandlerRegistry"]
    FIND["Findings<br/>rule_id, status, severity, hint"]
    OUT["Output<br/>table / JSON / SARIF / JUnit"]

    FILES --> SCAN --> INSP --> REG --> FIND --> OUT
```

| Stage | Source | What it does |
|---|---|---|
| Bounded static scanner | `handlers/_helpers.py` (`iter_project_files`), `inspection.py` | Walks the project root, skipping virtual environments, build output and configured `exclude` globs. Reads only regular files of at most 4 MiB and refuses symlinked paths; files that resolve outside the project root are skipped. |
| Project inspection | `doctor.py` (`Doctor._run_all_checks`), `deploy_config.py` | Detects the programming model from source with `ast` (never imports it), loads `[tool.azure-functions-doctor]`, and resolves the target Python, plan and settings with their provenance. |
| Rule registry | `assets/rules/v2.json`, `handlers/registry.py` | Selects rules for the profile, then dispatches each by its `type` to a handler. |
| Findings | `doctor.py` (`Doctor._run_all_checks`) | Maps handler results to `pass`/`warn`/`fail`/`skip` with severity, tier and hint. |
| Output | `cli.py` | Renders table, JSON, SARIF or JUnit and sets the exit status. |

**Static evidence, not host execution.** Doctor does not import your modules or start the app; the package_installed handler may use `importlib.util.find_spec` to check installed packages without importing them. Two bounded external invocations exist:
`func --version` to read the installed Core Tools version, and `git ls-files`
to see whether `local.settings.json` is tracked. A report therefore describes
what the files declare; it cannot prove the app starts or deploys.
If a referenced file is skipped (outside the project root, oversized, binary),
the report adds an `inspection_incomplete` warning instead of silently passing.

## Diagnostic Pipeline

`Doctor.run_all_checks()` is the entrypoint for a full diagnostic scan.

Execution flow:

0. `Doctor.__init__` reads project configuration and detects the programming model. When the project is not Python v2, rule execution is skipped and a single programming-model failure is reported.
1. Load rule asset (`assets/rules/v2.json`) or custom `rules_path`.
2. Validate rule asset against JSON schema.
3. Apply profile filter if `--profile` is given.
4. Dispatch each rule to its handler by the rule's `type` field.
5. Aggregate `SectionResult` list with per-item `CheckResult` entries.
6. Return `list[SectionResult]`, plus an `Inspection` section when evidence was skipped. The CLI derives the exit status from the section results (see [Exit Code Contract](#exit-code-contract)).

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant CLI as cli.py
    participant DOC as Doctor
    participant RULES as assets/v2.json
    participant HDLR as handlers/
    participant TR as target_resolver.py

    Dev->>CLI: azure-functions-doctor doctor --path ./my-project
    CLI->>DOC: Doctor(path, profile, rules_path)
    DOC->>RULES: load + schema-validate rules
    DOC->>DOC: apply profile filter
    loop each rule
        DOC->>HDLR: dispatch rule by type
        HDLR->>TR: resolve version targets (if needed)
        TR-->>HDLR: resolved value
        HDLR-->>DOC: CheckResult
    end
    DOC-->>CLI: list[SectionResult]
    CLI-->>Dev: formatted output (table/json/sarif/junit)
```

## Rule Asset Design

Rules are data, not code:

- Each rule is a JSON object with `id`, `category`, `label`, `type`, `condition`, and optional `hint`.
- Handlers dispatch on the rule's `type` field and evaluate `condition` against the target project.
- A new rule of an existing `type` needs only rule data. New rule behavior (a new `type` or evaluator) needs a handler in `handlers/` plus tests.

See [Rule Inventory](rule_inventory.md) and [RULE_POLICY](RULE_POLICY.md) for the full rule catalogue.

## Exit Code Contract

The CLI follows a strict exit code contract:

| Exit code | Meaning |
|---|---|
| `0` | No gating check failed (warnings and non-gating failures do not change it) |
| `1` | At least one section is `fail` because a gating rule failed, or an output file could not be written |
| `2` | Usage error (bad arguments) |

CI pipelines can rely on these codes directly. See [JSON Output Contract](json_output_contract.md) for structured output.

## Profile System

Profiles allow subsets of rules:

- Profile is a string selector, not a file-based system. Four profiles are accepted: `minimal` (only rules with `required=True`), `deploy` (core-group rules minus dev-environment checks — runtime/hosting/deployment correctness), `development` (dev-environment checks: venv, Python executable, Core Tools, local.settings), and `full` (default when omitted: all rules).
- Membership is computed in `azure_functions_doctor.profiles` from rule metadata (single source of truth shared with the generated rule inventory).
- Custom profile names raise `ValueError`; only the four names above are accepted.

See [Configuration](configuration.md) and [Minimal Profile](minimal_profile.md).

## Key Design Decisions

### 1. JSON rule assets over hardcoded checks

Every diagnostic check is defined as a JSON object in the rule inventory (`assets/rules/v2.json`). New checks are added by appending rule data — no Python handler changes required unless a new rule `type` is introduced.

### 2. HandlerRegistry type-based dispatch

The `handlers/` package (`registry.py`) maintains a `HandlerRegistry` that maps rule `type` strings to handler functions. The `Doctor` runner dispatches each rule to its handler by type, enabling extensibility without modifying dispatch logic.

### 3. Exit code contract

`cli.py` computes `gate_failed` as "any section has status `fail`" and exits `1` in that case. A failing rule that does not gate keeps its severity-based status (`fail` or `warn`) but receives an `(optional)` suffix, and leaves the exit code at `0`. Structured formats raise `typer.Exit(0)` explicitly; table mode returns normally. Exit code 2 is not explicitly coded — it is the default behaviour of Typer/Click when invoked with invalid arguments.

### 4. String-based profile selection

Profiles are not file-based. The `--profile` flag accepts `minimal`, `deploy`, `development`, or `full` (default when the flag is omitted: all rules). Membership is computed from rule metadata in `azure_functions_doctor.profiles` (`Doctor.run_all_checks()` filters with it). This avoids external profile file management while covering the common cases: gating CI on required rules (`minimal`) or on deployment correctness (`deploy`).

### 5. Typer CLI framework

The CLI uses Typer for argument parsing, help generation, and shell completion. This was chosen over argparse/Click for its decorator-driven API and automatic type inference from Python type hints.

## Related Documents

- [Usage Guide](usage.md)
- [Configuration](configuration.md)
- [Rules](rules.md)
- [Diagnostics](diagnostics.md)
- [Troubleshooting](troubleshooting.md)

## Sources

- [Azure Functions Python developer reference](https://learn.microsoft.com/en-us/azure/azure-functions/functions-reference-python)
- [Azure Functions host.json reference](https://learn.microsoft.com/en-us/azure/azure-functions/functions-host-json)
- [Supported languages in Azure Functions](https://learn.microsoft.com/en-us/azure/azure-functions/supported-languages)

## See Also

- [azure-functions-validation — Architecture](https://github.com/yeongseon/azure-functions-validation) — Request/response validation and serialization
- [azure-functions-openapi — Architecture](https://github.com/yeongseon/azure-functions-openapi) — API documentation and spec generation
- [azure-functions-logging — Architecture](https://github.com/yeongseon/azure-functions-logging) — Structured logging with contextvars
- [azure-functions-scaffold — Architecture](https://github.com/yeongseon/azure-functions-scaffold) — Project scaffolding CLI
- [azure-functions-langgraph — Architecture](https://github.com/yeongseon/azure-functions-langgraph) — LangGraph runtime exposure for Azure Functions
