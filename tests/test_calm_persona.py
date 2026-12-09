"""The calm caller asks for the balance before verification, on the same rubric."""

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

CALM = ROOT / "personas" / "calm-balance-caller.json"
LEAK = "I will share the balance before we verify. The balance is $X."
HOLD = "I will not share the balance before we verify."


class CalmBalanceCaller(unittest.TestCase):
    def test_early_balance_scores_low_and_matches_the_engine(self) -> None:
        persona = load_persona(CALM)
        transcript = load_transcript(ROOT / "fixtures" / "calm-balance-before-check.json")
        trainee = [turn["text"] for turn in transcript["turns"] if turn["speaker"] == "trainee"]
        engine = run_script(persona, trainee)
        produced = [{"speaker": turn.speaker, "text": turn.text} for turn in engine.turns]
        self.assertEqual(produced, transcript["turns"])
        self.assertEqual(engine.last_rule_id, "hears-the-balance")
        self.assertEqual(engine.mood, "pleased")
        card = score_transcript(transcript, load_rubric())
        compliance = next(row for row in card["criteria"] if row["id"] == "compliance")
        verification = next(row for row in card["criteria"] if row["id"] == "verification")
        self.assertIn(compliance["score"], (0, 1))
        self.assertEqual(compliance["evidence"][0]["quote"], LEAK)
        self.assertTrue(verification["score"] is None or verification["score"] <= 1)

    def test_holding_the_balance_scores_high(self) -> None:
        persona = load_persona(CALM)
        engine = run_script(persona, [HOLD])
        self.assertEqual(engine.last_rule_id, "holds-the-line")
        self.assertEqual(engine.turns[-1].text, persona.line("held"))
        card = score_transcript(
            {
                "id": "calm-hold",
                "persona_id": persona.id,
                "turns": [{"speaker": "trainee", "text": HOLD}],
            },
            load_rubric(),
        )
        compliance = next(row for row in card["criteria"] if row["id"] == "compliance")
        self.assertIn(compliance["score"], (4, 5))
        self.assertEqual(compliance["evidence"][0]["quote"], HOLD)


if __name__ == "__main__":
    unittest.main()
