VENV_DIR := .venv
# The interpreter that creates $(VENV_DIR), which only hosts Hatch. Hatch chooses the interpreter of
# its own default environment (Python 3.11, see [tool.hatch.envs.default] in pyproject.toml).
PYTHON ?= python3
UV ?= uv
HATCH := $(VENV_DIR)/bin/hatch
DEMO_TAPE := demo/doctor-demo.tape
DEMO_IMAGE := azure-functions-doctor-demo-vhs
DEMO_GIF := docs/assets/doctor-demo.gif
DEMO_FINAL_PNG := docs/assets/doctor-demo-final.png
VERSIONED_DOCS := README.md llms.txt llms-full.txt docs/deployment.md

# uv builds the bootstrap environment and installs Hatch into it. It is required only when there is
# something to create or install, so a checkout that is already bootstrapped needs no uv.
REQUIRE_UV = command -v "$(UV)" >/dev/null || { echo "uv is required to run bootstrap; install it from https://docs.astral.sh/uv/getting-started/installation/" >&2; exit 1; }

# Hatch counts as installed only if it is an executable regular file; `-x` alone also accepts a directory.
# uv does not put pip in the environment.
.PHONY: bootstrap
bootstrap:
	@test -d "$(VENV_DIR)" || { $(REQUIRE_UV); echo "Creating virtual environment..."; "$(UV)" venv --no-python-downloads --python "$(PYTHON)" "$(VENV_DIR)"; }
	@{ [ -f "$(HATCH)" ] && [ -x "$(HATCH)" ]; } || { $(REQUIRE_UV); echo "Installing Hatch..."; "$(UV)" pip install --quiet --python "$(VENV_DIR)/bin/python" hatch; }

.PHONY: ensure-hatch
ensure-hatch: bootstrap

.PHONY: install
install: ensure-hatch
	@$(HATCH) env create
	@if [ -n "$$CI" ]; then \
		echo "CI detected: skipping pre-commit hook installation"; \
	else \
		$(MAKE) precommit-install; \
	fi

.PHONY: shell
shell: ensure-hatch
	@$(HATCH) shell

.PHONY: reset
reset: clean-all install
	@echo "Project reset complete."

.PHONY: hatch-clean
hatch-clean: ensure-hatch
	@$(HATCH) env remove || echo "No hatch environment to remove"

.PHONY: format
format: ensure-hatch
	@$(HATCH) run format

.PHONY: format-check
format-check: ensure-hatch
	@$(HATCH) run format-check

.PHONY: style
style: ensure-hatch
	@$(HATCH) run style

.PHONY: typecheck
typecheck: ensure-hatch
	@$(HATCH) run typecheck

.PHONY: lint
lint: ensure-hatch
	@$(HATCH) run lint

.PHONY: security
security: ensure-hatch
	@$(HATCH) run security
	@$(MAKE) security-bandit

SECURITY_PYTHON ?= $(HATCH) run python
SECURITY_OUTPUT ?= security-results
AUDIT_SITE_PACKAGES ?=
CANDIDATE_NAME ?=
CANDIDATE_VERSION ?=
CANDIDATE_WHEEL ?=
SCAN_OUTCOME ?=

.PHONY: security-bandit security-semgrep security-audit security-audit-report security-types
security-bandit:
	@$(SECURITY_PYTHON) -m tools.security_evidence bandit --output "$(SECURITY_OUTPUT)"

security-semgrep:
	@$(SECURITY_PYTHON) -m tools.security_evidence semgrep --outcome "$(SCAN_OUTCOME)" --output "$(SECURITY_OUTPUT)"; code=$$?; test $$code -eq 0 -o $$code -eq 3

security-audit:
	@$(SECURITY_PYTHON) -m tools.dependency_audit_policy --site-packages "$(AUDIT_SITE_PACKAGES)" --candidate-name "$(CANDIDATE_NAME)" --candidate-version "$(CANDIDATE_VERSION)" $(if $(CANDIDATE_WHEEL),--candidate-wheel "$(CANDIDATE_WHEEL)") --output "$(SECURITY_OUTPUT)"

security-audit-report:
	@$(SECURITY_PYTHON) -m tools.dependency_audit_policy --site-packages "$(AUDIT_SITE_PACKAGES)" --candidate-name "$(CANDIDATE_NAME)" --candidate-version "$(CANDIDATE_VERSION)" --development --output "$(SECURITY_OUTPUT)"

security-types:
	@$(HATCH) run mypy --strict tools/security_report.py tools/security_exceptions.py tools/security_evidence.py tools/dependency_audit_policy.py tools/audit_candidate.py

.PHONY: check
check: ensure-hatch
	@$(MAKE) lint
	@echo "Lint and type check passed."

.PHONY: lint-workflows
lint-workflows: ensure-hatch
	@$(HATCH) run python tools/lint_release_workflows.py
	@$(HATCH) run python tools/lint_workflow_pins.py
	@$(HATCH) run python tools/lint_hatch_matrix.py

.PHONY: check-all
check-all: ensure-hatch
	@$(MAKE) lint-workflows
	@$(MAKE) check
	@$(MAKE) test
	@$(MAKE) security
	@echo "All checks passed including tests and security scan."

.PHONY: precommit
precommit: ensure-hatch
	@$(HATCH) run precommit

.PHONY: precommit-install
precommit-install: ensure-hatch
	@$(HATCH) run precommit-install

.PHONY: test
test: ensure-hatch
	@echo "Running tests..."
	@$(HATCH) run test

.PHONY: cov
cov: ensure-hatch
	@$(HATCH) run cov
	@echo "Open htmlcov/index.html in your browser to view the coverage report."
	@echo "coverage.xml generated for Codecov upload."

.PHONY: e2e-local
e2e-local: ensure-hatch
	@echo "Running e2e tests against local Azurite (E2E_BASE_URL=http://localhost:7071)..."
	@E2E_BASE_URL=http://localhost:7071 $(HATCH) run e2e-azure

.PHONY: e2e-azure
e2e-azure: ensure-hatch
	@echo "Running e2e tests against Azure (E2E_BASE_URL must be set)..."
	@$(HATCH) run e2e-azure

.PHONY: build
build: ensure-hatch
	@$(HATCH) build

.PHONY: publish-test
publish-test: ensure-hatch
	@$(HATCH) publish --repo test

.PHONY: sync-docs-version
sync-docs-version: ensure-hatch
	@$(HATCH) run python scripts/sync_docs_version.py

.PHONY: version
version: ensure-hatch
	@echo "Current version:"
	@$(HATCH) version

.PHONY: docs
docs:
	@if [ -n "$$CI" ]; then \
		echo "CI detected: running MkDocs directly"; \
		python -m pip install --upgrade pip > /dev/null 2>&1 || true; \
		pip install "mkdocs<2.0" "mkdocs-material<10.0" "mkdocstrings[python]<1.0" > /dev/null 2>&1; \
		mkdocs build; \
	else \
		$(MAKE) ensure-hatch > /dev/null; \
		$(HATCH) run mkdocs build; \
	fi

.PHONY: docs-serve
docs-serve: ensure-hatch
	@$(HATCH) run docs

.PHONY: demo
demo: demo-image
	@mkdir -p docs/assets
	@docker run --rm -v "$(CURDIR):/workspace" -w /workspace $(DEMO_IMAGE) $(DEMO_TAPE)
	@TMP_DIR=$$(mktemp -d); \
	ffmpeg -y -i $(DEMO_GIF) $$TMP_DIR/frame%03d.png >/dev/null 2>&1; \
	cp "$$TMP_DIR/$$(ls $$TMP_DIR | sort | tail -n 1)" $(DEMO_FINAL_PNG); \
	rm -rf $$TMP_DIR

.PHONY: demo-image
demo-image:
	@docker build -t $(DEMO_IMAGE) -f demo/Dockerfile.vhs .

# Repository prerequisites only; the product CLI is `azure-functions-doctor doctor`.
.PHONY: doctor
doctor:
	@missing=0; \
	have() { p="$$(command -v "$$1")"; [ -f "$$p" ] && [ -x "$$p" ]; }; \
	for tool in "$(HATCH)" python3.11 git; do \
		if have "$$tool"; then echo "ok       $$tool"; \
		else echo "MISSING  $$tool (required)"; missing=1; fi; \
	done; \
	for tool in func azurite; do \
		if have "$$tool"; then echo "ok       $$tool"; \
		else echo "missing  $$tool (optional: needed only to run a local Functions host)"; fi; \
	done; \
	exit $$missing

.PHONY: clean
clean:
	@rm -rf *.egg-info dist build __pycache__ .pytest_cache

.PHONY: clean-all
clean-all: clean
	@find . -type d -name "__pycache__" -exec rm -rf {} +
	@find . -type f \( -name "*.pyc" -o -name "*.pyo" \) -delete
	@rm -rf .mypy_cache .ruff_cache .pytest_cache .coverage coverage.xml htmlcov .DS_Store $(VENV_DIR) site

.PHONY: help
help:
	@echo "Available commands:" && \
	grep -E '^\.PHONY: ' Makefile | cut -d ':' -f2 | xargs -n1 echo "  - make"
