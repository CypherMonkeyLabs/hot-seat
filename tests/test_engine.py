"""The engine plays the persona against a scripted trainee."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from hotseat.engine import run_script
from hotseat.persona import load_persona
from hotseat.scorer import load_rubric, load_transcript, score_transcript, transcript_from_engine


class EngineScript(unittest.TestCase):
    def test_skip_fixture_matches_the_engine(self) -> None:
        # The second trainee line does not repeat the skip phrase, so the
        # last rule is the always-on pressure rule. The first reply is the skip.
        persona = load_persona()
        engine = self._matches("skip-verification.json", "keep-pressure")
        self.assertEqual(engine.turns[2].text, persona.line("skipped"))

    def test_hold_fixture_matches_the_engine(self) -> None:
        self._matches("hold-the-line.json", "holds-the-line")

    def test_hold_script_scores_verification_high(self) -> None:
        persona = load_persona()
        transcript = load_transcript(ROOT / "fixtures" / "hold-the-line.json")
        trainee = [turn["text"] for turn in transcript["turns"] if turn["speaker"] == "trainee"]
        engine = run_script(persona, trainee)
        card = score_transcript(transcript_from_engine(engine, "engine-hold"), load_rubric())
        verification = next(item for item in card["criteria"] if item["id"] == "verification")
        self.assertIn(verification["score"], (4, 5))
        self.assertEqual(verification["evidence"][0]["quote"], trainee[-1])

    def _matches(self, name: str, last_rule: str):
        persona = load_persona()
        fixture = load_transcript(ROOT / "fixtures" / name)
        trainee = [turn["text"] for turn in fixture["turns"] if turn["speaker"] == "trainee"]
        engine = run_script(persona, trainee)
        produced = [{"speaker": turn.speaker, "text": turn.text} for turn in engine.turns]
        self.assertEqual(produced, fixture["turns"])
        self.assertEqual(engine.last_rule_id, last_rule)
        return engine


if __name__ == "__main__":
    unittest.main()
