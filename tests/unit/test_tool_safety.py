"""Tests for the tool-safety demo in scripts/tool_safety.py."""

import importlib.util
import sys
from pathlib import Path
from types import ModuleType

import pytest
from pydantic import ValidationError

SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "tool_safety.py"


def _load_script() -> ModuleType:
    # scripts/ is not a package, so load the file by path.
    spec = importlib.util.spec_from_file_location("tool_safety", SCRIPT)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


tool_safety = _load_script()
VocabularyToolInput = tool_safety.VocabularyToolInput
generate_vocabulary = tool_safety.generate_vocabulary


# --- VocabularyToolInput validation ---


@pytest.mark.parametrize("level", ["N5", "N4"])
def test_input_accepts_supported_levels(level: str) -> None:
    request = VocabularyToolInput(level=level, count=5)
    assert request.level == level


@pytest.mark.parametrize("level", ["N3", "N1", "n5", ""])
def test_input_rejects_unsupported_levels(level: str) -> None:
    with pytest.raises(ValidationError):
        VocabularyToolInput(level=level, count=5)


@pytest.mark.parametrize("count", [1, 10])
def test_input_accepts_count_boundaries(count: int) -> None:
    assert VocabularyToolInput(level="N5", count=count).count == count


@pytest.mark.parametrize("count", [0, -1, 11, 1000])
def test_input_rejects_count_out_of_range(count: int) -> None:
    with pytest.raises(ValidationError):
        VocabularyToolInput(level="N5", count=count)


def test_input_rejects_missing_fields() -> None:
    with pytest.raises(ValidationError) as exc_info:
        VocabularyToolInput.model_validate({})
    missing = {error["loc"][0] for error in exc_info.value.errors()}
    assert missing == {"level", "count"}


def test_input_validates_tool_call_json_arguments() -> None:
    # Tool arguments arrive from the model as a JSON string.
    request = VocabularyToolInput.model_validate_json('{"level": "N4", "count": 3}')
    assert request.level == "N4"
    assert request.count == 3


def test_input_rejects_bad_tool_call_json_arguments() -> None:
    with pytest.raises(ValidationError):
        VocabularyToolInput.model_validate_json('{"level": "N4", "count": 50}')


# --- generate_vocabulary ---


def test_generate_vocabulary_returns_validated_request() -> None:
    request = VocabularyToolInput(level="N4", count=5)

    result = generate_vocabulary(user_id="user-123", request=request)

    assert result == {
        "user_id": "user-123",
        "level": "N4",
        "count": 5,
        "status": "validated",
    }


def test_generate_vocabulary_requires_user() -> None:
    request = VocabularyToolInput(level="N5", count=1)

    with pytest.raises(PermissionError, match="User authentication required"):
        generate_vocabulary(user_id="", request=request)
