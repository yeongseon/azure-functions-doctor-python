"""Extended tests for the handler registry pattern - covering missing code branches."""

from pathlib import Path
import tempfile
from unittest.mock import patch

from azure_functions_doctor.handlers import HandlerRegistry, Rule


def test_path_exists_optional() -> None:
    """Test _handle_path_exists with optional flag (line 291)."""
    registry = HandlerRegistry()
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        rule: Rule = {
            "id": "test_path_exists_optional",
            "type": "path_exists",
            "required": False,
            "condition": {
                "target": "nonexistent",
            },
        }
        result = registry.handle(rule, tmp_path)
        assert result["status"] == "fail"
        assert "optional" not in result["detail"]


def test_conditional_exists_durable_detection_exception() -> None:
    """Test _handle_conditional_exists with exception during durable scan (line 429)."""
    registry = HandlerRegistry()
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        # Create a .py file so the scan loop actually calls _read_project_python_file
        (tmp_path / "durable_func.py").write_text("# placeholder", encoding="utf-8")
        rule: Rule = {
            "id": "test_cond_exists_exc",
            "type": "conditional_exists",
            "condition": {
                "jsonpath": "$.extensions",
            },
        }

        # Patch _read_project_python_file to raise so the except branch is hit

        def read_with_error(path: Path) -> str:
            raise ValueError("Simulated read error")

        with patch(
            "azure_functions_doctor.handlers.generic._read_project_python_file",
            side_effect=read_with_error,
        ):
            result = registry.handle(rule, tmp_path)
            assert result["status"] == "fail"
            assert "internal_error" in result


class TestResolveHostJsonPath:
    """Direct coverage for the shared _resolve_host_json_path jsonpath helper."""

    def test_resolves_dotted_path_with_dollar_prefix(self) -> None:
        from azure_functions_doctor.handlers._helpers import _resolve_host_json_path

        data = {"extensions": {"durableTask": {"hubName": "h"}}}
        assert _resolve_host_json_path(data, "$.extensions.durableTask.hubName") == "h"

    def test_resolves_path_without_dollar_prefix(self) -> None:
        from azure_functions_doctor.handlers._helpers import _resolve_host_json_path

        data = {"version": "2.0"}
        assert _resolve_host_json_path(data, "version") == "2.0"

    def test_missing_path_returns_sentinel(self) -> None:
        from azure_functions_doctor.handlers._helpers import (
            _HOST_JSON_MISSING,
            _resolve_host_json_path,
        )

        data: dict[str, object] = {"extensions": {}}
        assert _resolve_host_json_path(data, "$.extensions.missing") is _HOST_JSON_MISSING

    def test_empty_path_returns_root(self) -> None:
        from azure_functions_doctor.handlers._helpers import _resolve_host_json_path

        data = {"a": 1}
        assert _resolve_host_json_path(data, "$.") == data
