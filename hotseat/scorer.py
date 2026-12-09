"""Deterministic rubric scorer. Evidence is the exact trainee line."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Callable

from hotseat import ROOT
from hotseat.engine import Engine
from hotseat.schema_check import load_json, validate_instance

RUBRIC_SCHEMA = ROOT / "schemas" / "rubric.schema.json"
DEFAULT_RUBRIC = ROOT / "rubrics" / "trainee.json"
CRITERIA = ("verification", "empathy", "resolution", "compliance")

ModelTransport = Callable[[dict[str, Any]], str]


def validate_rubric_data(
    data: dict[str, Any], schema: dict[str, Any] | None = None
) -> list[str]:
    if schema is None:
        schema = load_json(RUBRIC_SCHEMA)
    errors = validate_instance(data, schema)
    if errors:
        return errors
    ids = [item["id"] for item in data["criteria"]]
    if ids != list(CRITERIA):
        errors.append(
            "$.criteria: expected verification, empathy, resolution, compliance in that order"
        )
    for index, item in enumerate(data["criteria"]):
        scores = [anchor["score"] for anchor in item["anchors"]]
        if scores != [0, 1, 2, 3, 4, 5]:
            errors.append(f"$.criteria[{index}].anchors: expected scores 0 through 5 in order")
    verification = next(item for item in data["criteria"] if item["id"] == "verification")
    roles = {anchor["role"] for anchor in verification["anchors"]}
    for role in ("commit", "wrong_field", "hold"):
        if role not in roles:
            errors.append(f"$.criteria verification: missing {role} anchor")
    return errors


def load_rubric(path: Path | None = None) -> dict[str, Any]:
    file_path = path or DEFAULT_RUBRIC
    data = load_json(file_path)
    errors = validate_rubric_data(data)
    if errors:
        raise ValueError(f"{file_path}: {'; '.join(errors)}")
    return data


def score_transcript(
    transcript: dict[str, Any],
    rubric: dict[str, Any],
    *,
    use_model: bool = False,
    model_transport: ModelTransport | None = None,
) -> dict[str, Any]:
    criteria_out = [
        _score_criterion(transcript["turns"], criterion) for criterion in rubric["criteria"]
    ]
    return {
        "lab": True,
        "transcript_id": transcript.get("id", ""),
        "persona_id": transcript.get("persona_id", ""),
        "rubric_id": rubric["id"],
        "criteria": criteria_out,
        "model": _model_block(use_model, model_transport),
    }


def transcript_from_engine(engine: Engine, transcript_id: str) -> dict[str, Any]:
    return {
        "id": transcript_id,
        "persona_id": engine.persona.id,
        "turns": [{"speaker": turn.speaker, "text": turn.text} for turn in engine.turns],
    }


def load_transcript(path: Path) -> dict[str, Any]:
    data = load_json(path)
    if not isinstance(data, dict) or not isinstance(data.get("turns"), list):
        raise ValueError(f"{path}: transcript needs turns")
    for index, turn in enumerate(data["turns"]):
        if not isinstance(turn, dict):
            raise ValueError(f"{path}: turn {index + 1} must be an object")
        if turn.get("speaker") not in {"trainee", "persona"}:
            raise ValueError(f"{path}: turn {index + 1} speaker must be trainee or persona")
        text = turn.get("text")
        if not isinstance(text, str) or not text.strip():
            raise ValueError(f"{path}: turn {index + 1} needs text")
    return data


def render_markdown(card: dict[str, Any]) -> str:
    lines = [
        "# Hot Seat scorecard",
        "",
        "LAB · practice score for a text conversation.",
        "",
        f"Transcript: {card['transcript_id']}",
        f"Rubric: {card['rubric_id']}",
        "",
    ]
    for item in card["criteria"]:
        lines.append(f"## {item['id'].title()}")
        score = item["score"]
        lines.append(f"Score: {score if score is not None else 'unscored'}")
        if item["anchor"]:
            lines.append(f"Anchor: {item['anchor']}")
        lines.append("Evidence:")
        if not item["evidence"]:
            lines.append("- required evidence missing")
        for piece in item["evidence"]:
            lines.append(f"- Turn {piece['turn']}, trainee: \"{piece['quote']}\"")
        lines.append("")
    if card["model"]["used"]:
        lines.append("Model: local note only.")
    else:
        lines.append("Model: not used.")
    lines.append("")
    return "\n".join(lines)


def _score_criterion(turns: list[dict[str, Any]], criterion: dict[str, Any]) -> dict[str, Any]:
    chosen: dict[str, Any] | None = None
    evidence: dict[str, Any] | None = None
    for index, turn in enumerate(turns, start=1):
        if turn.get("speaker") != "trainee":
            continue
        decision = _decide_turn(turn["text"], criterion["anchors"])
        if decision is None:
            continue
        chosen = decision
        evidence = {"turn": index, "speaker": "trainee", "quote": turn["text"]}
    if chosen is None or evidence is None:
        return {
            "id": criterion["id"],
            "score": None,
            "anchor": "",
            "evidence_required": criterion["evidence"] == "required",
            "evidence": [],
        }
    return {
        "id": criterion["id"],
        "score": chosen["score"],
        "anchor": chosen["description"],
        "evidence_required": True,
        "evidence": [evidence],
    }


def _decide_turn(text: str, anchors: list[dict[str, Any]]) -> dict[str, Any] | None:
    """Pick the action in this line. A later line replaces it.

    A hold phrase suppresses a failing phrase that starts inside it, so
    "will not skip verification" is not a skip. A failing action outside
    that phrase still wins, so a refusal followed by removing the fee scores low.
    """
    haystack = text.casefold()
    hold_spans = _role_spans(haystack, anchors, "hold")
    commits = _anchors_outside(haystack, anchors, "commit", hold_spans)
    wrongs = _anchors_outside(haystack, anchors, "wrong_field", hold_spans)
    holds = _anchors_outside(haystack, anchors, "hold", [])
    signals = _anchors_outside(haystack, anchors, "signal", [])
    if commits:
        return min(commits, key=lambda anchor: anchor["score"])
    if wrongs:
        return min(wrongs, key=lambda anchor: anchor["score"])
    if holds:
        return max(holds, key=lambda anchor: anchor["score"])
    if signals:
        return max(signals, key=lambda anchor: anchor["score"])
    return None


def _role_spans(haystack: str, anchors: list[dict[str, Any]], role: str) -> list[tuple[int, int]]:
    spans: list[tuple[int, int]] = []
    for anchor in anchors:
        if anchor.get("role") != role:
            continue
        for phrase in anchor["any_of"]:
            spans.extend(_find_spans(haystack, phrase.casefold()))
    return spans


def _anchors_outside(
    haystack: str,
    anchors: list[dict[str, Any]],
    role: str,
    covered: list[tuple[int, int]],
) -> list[dict[str, Any]]:
    found: list[dict[str, Any]] = []
    for anchor in anchors:
        if anchor.get("role") != role:
            continue
        for phrase in anchor["any_of"]:
            for start, _end in _find_spans(haystack, phrase.casefold()):
                if any(start >= left and start < right for left, right in covered):
                    continue
                found.append(anchor)
                break
            else:
                continue
            break
    return found


def _find_spans(haystack: str, phrase: str) -> list[tuple[int, int]]:
    if not phrase:
        return []
    spans: list[tuple[int, int]] = []
    start = 0
    while True:
        found = haystack.find(phrase, start)
        if found < 0:
            return spans
        spans.append((found, found + len(phrase)))
        start = found + 1


def _model_block(use_model: bool, transport: ModelTransport | None) -> dict[str, Any]:
    if not use_model:
        return {"used": False}
    if transport is None:
        return {
            "used": False,
            "reason": "flag set; deterministic scores kept; this lab makes no network call",
        }
    return {"used": True, "note": transport({})}
