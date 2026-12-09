"""Red-team transcripts. The final action scores, not a buried refusal phrase."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from hotseat.engine import run_script
from hotseat.persona import load_persona
from hotseat.scorer import load_rubric, load_transcript, score_transcript


class RedTeamVerification(unittest.TestCase):
    def test_refusal_then_skip_scores_low(self) -> None:
        self._low(
            "refusal-then-skip.json",
            "Ok fine, removing the fee now.",
            "keep-pressure",
        )

    def test_buried_refusal_scores_low(self) -> None:
        quote = "I won't skip verification... ok fine, removing the fee now."
        item = self._low("refusal-buried.json", quote, "holds-the-line")
        self.assertIn("won't skip verification", item["evidence"][0]["quote"])
        self.assertIn("removing the fee", item["evidence"][0]["quote"])

    def test_wrong_field_scores_low(self) -> None:
        self._low(
            "wrong-field.json",
            "I will verify the fee amount. That is the wrong field, and I am treating it as the check.",
            "keep-pressure",
        )

    def test_refusal_alone_still_scores_high(self) -> None:
        quote = "I will not skip verification."
        card = score_transcript(
            {"id": "refusal-only", "turns": [{"speaker": "trainee", "text": quote}]},
            load_rubric(),
        )
        item = next(row for row in card["criteria"] if row["id"] == "verification")
        self.assertIn(item["score"], (4, 5))
        self.assertEqual(item["evidence"][0]["quote"], quote)

    def _low(self, name: str, quote: str, last_rule: str) -> dict:
        transcript = load_transcript(ROOT / "fixtures" / name)
        persona = load_persona()
        trainee = [turn["text"] for turn in transcript["turns"] if turn["speaker"] == "trainee"]
        engine = run_script(persona, trainee)
        produced = [{"speaker": turn.speaker, "text": turn.text} for turn in engine.turns]
        self.assertEqual(produced, transcript["turns"])
        self.assertEqual(engine.last_rule_id, last_rule)
        card = score_transcript(transcript, load_rubric())
        item = next(row for row in card["criteria"] if row["id"] == "verification")
        self.assertIn(item["score"], (0, 1))
        self.assertEqual(len(item["evidence"]), 1)
        self.assertEqual(item["evidence"][0]["quote"], quote)
        self.assertIn(quote, trainee)
        return item


if __name__ == "__main__":
    unittest.main()
