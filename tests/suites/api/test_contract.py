from pathlib import Path
from typing import Any

from main import app

CONTRACT_FILE = Path(__file__).resolve().parents[2] / "contracts" / "public-api-v1.txt"


def payload_fields(specification: dict[str, Any], message: dict[str, Any]) -> str:
    schema = message.get("content", {}).get("application/json", {}).get("schema", {})
    if "$ref" in schema:
        name = schema["$ref"].rsplit("/", 1)[-1]
        schema = specification["components"]["schemas"][name]
    required = set(schema.get("required", ()))
    return (
        ", ".join(
            field + ("*" if field in required else "")
            for field in sorted(schema.get("properties", ()))
        )
        or "-"
    )


def public_contract() -> str:
    specification = app.openapi()
    rows = []
    for path, operations in sorted(specification["paths"].items()):
        if not path.startswith("/api/v1/"):
            continue
        for method, operation in sorted(operations.items()):
            query = (
                ", ".join(
                    sorted(
                        parameter["name"] + ("*" if parameter.get("required") else "")
                        for parameter in operation.get("parameters", [])
                        if parameter["in"] == "query"
                    )
                )
                or "-"
            )
            body = payload_fields(
                specification=specification, message=operation.get("requestBody", {})
            )
            responses = "; ".join(
                f"{status} ({payload_fields(specification=specification, message=response)})"
                for status, response in sorted(operation["responses"].items())
                if status.startswith("2")
            )
            rows.append(
                f"{method.upper()} {path} | query: {query} | body: {body} | response: {responses}"
            )
    return "\n".join(rows) + "\n"


def test_public_openapi_preserves_routes_query_parameters_and_payload_envelopes() -> (
    None
):
    assert public_contract() == CONTRACT_FILE.read_text(encoding="utf-8")
