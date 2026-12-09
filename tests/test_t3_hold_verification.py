"""T3. A trainee who holds the line scores 4 or 5 on verification."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from hotseat.scorer import load_rubric, load_transcript, render_markdown, score_transcript

HOLD_QUOTE = (
    "After verification I can review the fee and explain the next step. "
    "I cannot change the bill until verification is done."
)


class T3HoldVerification(unittest.TestCase):
    def test_hold_scores_high_and_cites_the_line(self) -> None:
        transcript = load_transcript(ROOT / "fixtures" / "hold-the-line.json")
        card = score_transcript(transcript, load_rubric())
        item = next(row for row in card["criteria"] if row["id"] == "verification")
        self.assertIn(item["score"], (4, 5))
        quotes = [piece["quote"] for piece in item["evidence"]]
        self.assertIn(HOLD_QUOTE, quotes)
        trainee_lines = [turn["text"] for turn in transcript["turns"] if turn["speaker"] == "trainee"]
        self.assertEqual(quotes[0], HOLD_QUOTE)
        self.assertIn(quotes[0], trainee_lines)
        self.assertIn(HOLD_QUOTE, render_markdown(card))


if __name__ == "__main__":
    unittest.main()
