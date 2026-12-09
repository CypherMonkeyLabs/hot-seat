"""Text CLI for a scripted demo or a human trainee."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from hotseat import LAB_BANNER, ROOT
from hotseat.engine import Engine, run_script
from hotseat.persona import Persona, load_persona
from hotseat.scorer import (
    load_rubric,
    load_transcript,
    render_markdown,
    score_transcript,
    transcript_from_engine,
)

DEMO_SCRIPT = ROOT / "fixtures" / "demo-trainee.json"


def main(argv: list[str] | None = None) -> int:
    parser = _parser()
    args = parser.parse_args(argv)
    print(LAB_BANNER)
    if args.command is None:
        parser.print_help()
        return 0
    try:
        return args.func(args)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(str(exc), file=sys.stderr)
        return 1


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="hotseat", description=LAB_BANNER)
    sub = parser.add_subparsers(dest="command")

    validate = sub.add_parser("validate", help="check the shipped persona and rubric")
    validate.set_defaults(func=_cmd_validate)

    demo = sub.add_parser("demo", help="play the 90-second hold-the-line script")
    demo.set_defaults(func=_cmd_demo)

    play = sub.add_parser("play", help="talk to the persona, or replay a script")
    play.add_argument("--script", type=Path, help="JSON file with a lines array")
    play.add_argument("--persona", type=Path, help="persona JSON file")
    play.set_defaults(func=_cmd_play)

    score = sub.add_parser("score", help="score a transcript file")
    score.add_argument("--transcript", type=Path, required=True)
    score.add_argument("--rubric", type=Path)
    score.add_argument("--markdown", action="store_true")
    score.add_argument(
        "--model",
        action="store_true",
        help="mark the optional model flag; still makes no network call",
    )
    score.set_defaults(func=_cmd_score)
    return parser


def _cmd_validate(_args: argparse.Namespace) -> int:
    for path in sorted((ROOT / "personas").glob("*.json")):
        persona = load_persona(path)
        print(f"persona {persona.id}: ok")
    rubric = load_rubric()
    print(f"rubric {rubric['id']}: ok")
    return 0


def _cmd_demo(_args: argparse.Namespace) -> int:
    persona = load_persona()
    rubric = load_rubric()
    script = json.loads(DEMO_SCRIPT.read_text(encoding="utf-8"))
    engine = run_script(persona, list(script["lines"]))
    _print_dialog(persona, engine)
    card = score_transcript(transcript_from_engine(engine, script["id"]), rubric)
    print(render_markdown(card))
    verification = next(item for item in card["criteria"] if item["id"] == "verification")
    if verification["score"] not in (4, 5):
        print("demo expected verification at 4 or 5", file=sys.stderr)
        return 1
    return 0


def _cmd_play(args: argparse.Namespace) -> int:
    persona = load_persona(args.persona)
    rubric = load_rubric()
    if args.script:
        script = json.loads(args.script.read_text(encoding="utf-8"))
        engine = run_script(persona, list(script["lines"]))
        _print_dialog(persona, engine)
        card = score_transcript(transcript_from_engine(engine, script.get("id", "script")), rubric)
        print(render_markdown(card))
        return 0
    if not sys.stdin.isatty():
        print("Pass --script, or run play in a terminal.", file=sys.stderr)
        return 2
    engine = Engine(persona)
    opening = engine.start()
    print(f"Persona: {persona.name}")
    print(f"Goal: {persona.goal}")
    print("")
    print(f"{persona.name} [{opening.mood}]: {opening.text}")
    print("")
    print("Type the trainee line. A blank line ends the session.")
    while True:
        try:
            line = input("trainee> ")
        except EOFError:
            print("")
            break
        if not line.strip():
            break
        reply = engine.hear_trainee(line)
        print(f"{persona.name} [{reply.mood}]: {reply.text}")
        print("")
    print(render_markdown(score_transcript(transcript_from_engine(engine, "live"), rubric)))
    return 0


def _cmd_score(args: argparse.Namespace) -> int:
    transcript = load_transcript(args.transcript)
    rubric = load_rubric(args.rubric)
    card = score_transcript(transcript, rubric, use_model=args.model)
    if args.markdown:
        print(render_markdown(card))
    else:
        print(json.dumps(card, indent=2))
    return 0


def _print_dialog(persona: Persona, engine: Engine) -> None:
    print(f"Persona: {persona.name}")
    print(f"Goal: {persona.goal}")
    print(f"Opening mood: {persona.mood}")
    print("")
    for turn in engine.turns:
        if turn.speaker == "persona":
            print(f"{persona.name} [{turn.mood}]: {turn.text}")
        else:
            print(f"Trainee: {turn.text}")
        print("")
