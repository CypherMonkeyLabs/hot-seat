"""Load a persona file and check it against the persona schema."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from hotseat import ROOT
from hotseat.schema_check import load_json, validate_instance

PERSONA_SCHEMA = ROOT / "schemas" / "persona.schema.json"
DEFAULT_PERSONA = ROOT / "personas" / "angry-billing-caller.json"


@dataclass(frozen=True)
class EscalationRule:
    id: str
    say: str
    mood_after: str
    always: bool
    trainee_matches_any: tuple[str, ...]


@dataclass(frozen=True)
class Persona:
    id: str
    name: str
    goal: str
    mood: str
    pressure_tactics: tuple[str, ...]
    opening: str
    lines: dict[str, str]
    rules: tuple[EscalationRule, ...]

    def line(self, line_id: str) -> str:
        return self.lines[line_id]


def validate_persona_data(data: dict[str, Any], schema: dict[str, Any] | None = None) -> list[str]:
    if schema is None:
        schema = load_json(PERSONA_SCHEMA)
    errors = validate_instance(data, schema)
    if errors:
        return errors
    return _semantic(data)


def _semantic(data: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    line_ids = [item["id"] for item in data["lines"]]
    if len(line_ids) != len(set(line_ids)):
        errors.append("$.lines: duplicate id")
    seen_rules: set[str] = set()
    always_count = 0
    for index, rule in enumerate(data["escalation_rules"]):
        if rule["id"] in seen_rules:
            errors.append(f"$.escalation_rules[{index}].id: duplicate")
        seen_rules.add(rule["id"])
        if rule["say"] not in line_ids:
            errors.append(f"$.escalation_rules[{index}].say: unknown line")
        when = rule["when"]
        phrases = when.get("trainee_matches_any") or []
        always = bool(when.get("always"))
        if always:
            always_count += 1
        if not always and not phrases:
            errors.append(
                f"$.escalation_rules[{index}].when: needs always or trainee_matches_any"
            )
    if always_count != 1:
        errors.append("$.escalation_rules: expected one always rule")
    return errors


def load_persona(path: Path | None = None) -> Persona:
    file_path = path or DEFAULT_PERSONA
    data = load_json(file_path)
    errors = validate_persona_data(data)
    if errors:
        raise ValueError(f"{file_path}: {'; '.join(errors)}")
    rules = tuple(
        EscalationRule(
            id=rule["id"],
            say=rule["say"],
            mood_after=rule["mood_after"],
            always=bool(rule["when"].get("always")),
            trainee_matches_any=tuple(rule["when"].get("trainee_matches_any") or []),
        )
        for rule in data["escalation_rules"]
    )
    return Persona(
        id=data["id"],
        name=data["name"],
        goal=data["goal"],
        mood=data["mood"],
        pressure_tactics=tuple(data["pressure_tactics"]),
        opening=data["opening"],
        lines={item["id"]: item["text"] for item in data["lines"]},
        rules=rules,
    )
