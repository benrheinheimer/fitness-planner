from typing import TypeVar

from anthropic import Anthropic
from pydantic import BaseModel

MODEL = "claude-sonnet-4-6"
MAX_TOKENS = 16000

T = TypeVar("T", bound=BaseModel)


# Schema keywords the Anthropic structured-outputs API rejects. Pydantic still
# validates them client-side after parsing, so stripping them is safe.
_UNSUPPORTED_KEYS = {
    "minimum",
    "maximum",
    "exclusiveMinimum",
    "exclusiveMaximum",
    "multipleOf",
    "minLength",
    "maxLength",
    "pattern",
    "minItems",
    "maxItems",
    "uniqueItems",
    "minProperties",
    "maxProperties",
}


def _strictify_schema(schema: dict) -> dict:
    """Recursively add additionalProperties: false to every object in the schema,
    and strip keywords the structured-outputs API doesn't support."""
    if not isinstance(schema, dict):
        return schema

    # Drop unsupported keywords at this level
    for key in list(schema.keys()):
        if key in _UNSUPPORTED_KEYS:
            del schema[key]

    # If this node describes an object, lock it down
    if schema.get("type") == "object":
        schema["additionalProperties"] = False

    # Recurse into properties
    if "properties" in schema and isinstance(schema["properties"], dict):
        for value in schema["properties"].values():
            _strictify_schema(value)

    # Recurse into array item schemas
    if "items" in schema:
        _strictify_schema(schema["items"])

    # Recurse into pydantic-style $defs / definitions
    for defs_key in ("$defs", "definitions"):
        if defs_key in schema and isinstance(schema[defs_key], dict):
            for value in schema[defs_key].values():
                _strictify_schema(value)

    # Recurse into anyOf / oneOf / allOf
    for combinator in ("anyOf", "oneOf", "allOf"):
        if combinator in schema and isinstance(schema[combinator], list):
            for value in schema[combinator]:
                _strictify_schema(value)

    return schema


def call_structured(
    client: Anthropic,
    system: str,
    user_message: str,
    output_model: type[T],
) -> T:
    """Call Claude and parse the response into the given Pydantic model."""
    schema = _strictify_schema(output_model.model_json_schema())
    response = client.messages.create(
        model=MODEL,
        max_tokens=MAX_TOKENS,
        thinking={"type": "disabled"},
        system=system,
        messages=[{"role": "user", "content": user_message}],
        output_config={
            "format": {
                "type": "json_schema",
                "schema": schema,
            }
        },
    )
    text = next(b.text for b in response.content if b.type == "text")
    return output_model.model_validate_json(text)


def call_text(
    client: Anthropic,
    system: str,
    user_message: str,
) -> str:
    """Call Claude for a plain text response."""
    response = client.messages.create(
        model=MODEL,
        max_tokens=MAX_TOKENS,
        thinking={"type": "disabled"},
        system=system,
        messages=[{"role": "user", "content": user_message}],
    )
    return next(b.text for b in response.content if b.type == "text")
