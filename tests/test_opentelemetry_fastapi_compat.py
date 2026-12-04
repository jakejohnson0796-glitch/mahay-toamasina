import inspect
from pathlib import Path

from opentelemetry import _logs


ROOT = Path(__file__).resolve().parents[1]


def test_fastapi_legacy_logging_api_is_pinned_to_compatible_opentelemetry():
    requirements = (ROOT / "requirements.txt").read_text(encoding="utf-8")
    assert "opentelemetry-api==1.45.0" in requirements

    signature = inspect.signature(_logs.get_logger)
    parameters = list(signature.parameters.values())
    assert [parameter.name for parameter in parameters[:3]] == [
        "instrumenting_module_name",
        "instrumenting_library_version",
        "logger_provider",
    ]
    assert parameters[1].kind is inspect.Parameter.POSITIONAL_OR_KEYWORD
    assert parameters[2].kind is inspect.Parameter.POSITIONAL_OR_KEYWORD
    assert signature.parameters["schema_url"].kind is inspect.Parameter.POSITIONAL_OR_KEYWORD
