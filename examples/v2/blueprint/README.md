# Blueprint Example

Demonstrates the `func.Blueprint()` pattern for modular Azure Functions Python v2 apps.
The HTTP trigger is defined in `http_blueprint.py` and registered into the main app via `app.register_functions(bp)`.

## Project Structure

```
blueprint/
├── function_app.py          # FunctionApp() + register_functions(bp)
├── http_blueprint.py       # Blueprint with @bp.route()
├── host.json               # extensionBundle v4
├── requirements.txt
├── local.settings.sample.json  # copy to local.settings.json before running
├── .funcignore
└── .gitignore
```

## Run Locally

```bash
cd examples/v2/blueprint
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp local.settings.sample.json local.settings.json
func start
```

## Diagnose offline

From the repository root, use the installed Doctor CLI to scan the checked-in
example before starting the Functions host:

```bash
azure-functions-doctor doctor --path examples/v2/blueprint --profile deploy --format json --output blueprint-report.json
```

No Azure subscription, Functions Core Tools or installed example dependencies are
needed for this static scan. The `deploy` profile includes the optional Blueprint
registration check, unlike the required-check-only `minimal` profile.

The checked-in `function_app.py` imports `bp` from `http_blueprint.py` and registers
it on the main `FunctionApp` with `app.register_functions(bp)`. The Blueprint module
defines the HTTP route with `@bp.route()`. Doctor can follow these source-level
relationships and identify both the v2 programming model and registration.

Inspect the actual JSON report using stable rule identifiers:

```bash
python - <<'PYTHON'
import json
from pathlib import Path

report = json.loads(Path("blueprint-report.json").read_text(encoding="utf-8"))
items = {
    item["rule_id"]: item
    for section in report["results"]
    for item in section["items"]
}
assert report["metadata"]["programming_model"] == "v2"
for rule in ("check_programming_model_v2", "check_blueprint_registration"):
    assert items[rule]["status"] == "pass", items[rule]
    print(rule, items[rule]["status"], items[rule]["value"])
PYTHON
```

With Doctor 0.23.4 and Python 3.12, the command exited `0` and the assertions
printed:

```text
check_programming_model_v2 pass Python v2 programming model detected (static analysis)
check_blueprint_registration pass All detected Blueprint aliases are registered
```

These findings describe the source and configuration Doctor can inspect, not a
runtime guarantee. Doctor does not import or execute the FunctionApp, start the
host, invoke the route, or validate a deployed Azure resource. Dynamic imports
and registrations may not be statically resolved. Other diagnostic findings
can vary with the environment, so use Doctor's original exit status as the
validation gate.

To verify the function actually runs, follow [Run Locally](#run-locally) and send
an HTTP request to the host separately.
