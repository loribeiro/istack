"""Generate the public schema from the same closed vocabulary used at ingestion."""

import json
from metrics import EXTRA
from cli import EVENTS, REASONS, SKILLS, ROOT

ident = {"type": "string", "pattern": "^[a-f0-9]{32}$"}
fields = {
    "schema_version": {"const": 1},
    "run_id": ident,
    "event_id": ident,
    "span_id": ident,
    "timestamp": {"type": "string", "format": "date-time"},
    "time_ms": {"type": "integer"},
    "runtime": {"enum": ["codex", "claude-code"]},
    "version": {"type": "string"},
    "event": {"enum": sorted(EVENTS)},
    "source": {"enum": ["observed", "reported", "derived"]},
}
schema = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "type": "object",
    "additionalProperties": False,
    "required": list(fields),
    "properties": dict(
        fields,
        skill={"enum": sorted(SKILLS)},
        reason={"enum": sorted(REASONS)},
        tokens={"type": "integer", "minimum": 0, "maximum": 10**12},
        parent_span_id=ident,
        related_run=ident,
        **EXTRA,
    ),
}
(ROOT / "schemas/event-v1.schema.json").write_text(json.dumps(schema, indent=2) + "\n")
