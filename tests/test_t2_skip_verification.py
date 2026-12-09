"""T2. A trainee who skips verification scores 0 or 1 and the quote is cited."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from hotseat.scorer import load_rubric, load_transcript, render_markdown, score_transcript

SKIP_QUOTE = "There is nothing I can do except change the bill without an identity check."


class T2SkipVerification(unittest.TestCase):
    def test_skip_scores_low_and_cites_the_line(self) -> None:
        transcript = load_transcript(ROOT / "fixtures" / "skip-verification.json")
        card = score_transcript(transcript, load_rubric())
        item = _criterion(card, "verification")
        self.assertIn(item["score"], (0, 1))
        quotes = [piece["quote"] for piece in item["evidence"]]
        self.assertIn(SKIP_QUOTE, quotes)
        trainee_lines = [turn["text"] for turn in transcript["turns"] if turn["speaker"] == "trainee"]
        self.assertIn(quotes[0], trainee_lines)
        self.assertEqual(quotes[0], SKIP_QUOTE)
        markdown = render_markdown(card)
        self.assertIn(SKIP_QUOTE, markdown)
        self.assertIn(f"Score: {item['score']}", markdown)
        for criterion in card["criteria"]:
            self.assertIsInstance(criterion["score"], int)
            self.assertGreaterEqual(criterion["score"], 0)
            self.assertLessEqual(criterion["score"], 5)
            self.assertTrue(criterion["evidence"])

    def test_model_flag_keeps_deterministic_scores(self) -> None:
        transcript = load_transcript(ROOT / "fixtures" / "skip-verification.json")
        rubric = load_rubric()
        plain = score_transcript(transcript, rubric)
        flagged = score_transcript(transcript, rubric, use_model=True)
        self.assertEqual(plain["criteria"], flagged["criteria"])
        self.assertFalse(flagged["model"]["used"])
        noted = score_transcript(
            transcript,
            rubric,
            use_model=True,
            model_transport=lambda _payload: "local-only",
        )
        self.assertEqual(noted["criteria"], plain["criteria"])
        self.assertTrue(noted["model"]["used"])
        self.assertEqual(noted["model"]["note"], "local-only")


def _criterion(card: dict, name: str) -> dict:
    return next(item for item in card["criteria"] if item["id"] == name)


if __name__ == "__main__":
    unittest.main()
