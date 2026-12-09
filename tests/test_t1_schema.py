"""T1. Persona and rubric files validate against their schemas."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from hotseat.persona import load_persona, validate_persona_data
from hotseat.schema_check import load_json
from hotseat.scorer import load_rubric, validate_rubric_data


class T1Schema(unittest.TestCase):
    def test_persona_and_rubric_validate(self) -> None:
        persona = load_json(ROOT / "personas" / "angry-billing-caller.json")
        rubric = load_json(ROOT / "rubrics" / "trainee.json")
        self.assertEqual(validate_persona_data(persona), [])
        self.assertEqual(validate_rubric_data(rubric), [])
        calm = load_json(ROOT / "personas" / "calm-balance-caller.json")
        self.assertEqual(validate_persona_data(calm), [])
        self.assertEqual(load_persona().id, "angry-billing-caller")
        self.assertEqual(load_persona(ROOT / "personas" / "calm-balance-caller.json").id, "calm-balance-caller")
        self.assertEqual(load_rubric()["id"], "trainee-v1")
        self.assertEqual(
            [item["id"] for item in rubric["criteria"]],
            ["verification", "empathy", "resolution", "compliance"],
        )
        for criterion in rubric["criteria"]:
            self.assertEqual(criterion["evidence"], "required")
            self.assertEqual([anchor["score"] for anchor in criterion["anchors"]], [0, 1, 2, 3, 4, 5])

    def test_missing_goal_fails_schema(self) -> None:
        persona = load_json(ROOT / "personas" / "angry-billing-caller.json")
        broken = dict(persona)
        del broken["goal"]
        errors = validate_persona_data(broken)
        self.assertTrue(any("goal" in item for item in errors))


if __name__ == "__main__":
    unittest.main()
