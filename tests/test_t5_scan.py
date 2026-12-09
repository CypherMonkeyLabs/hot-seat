"""T5. The lab tree has no keys, tokens, or phone numbers."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from hotseat.scan import scan_text, scan_tree


class T5Scan(unittest.TestCase):
    def test_lab_tree_is_clean(self) -> None:
        report = scan_tree(ROOT)
        self.assertGreater(report.files_scanned, 0)
        self.assertEqual(
            [(item.file, item.line, item.rule) for item in report.findings],
            [],
        )

    def test_detector_flags_a_constructed_phone_and_key(self) -> None:
        phone = "555" + "-010-" + "0199"
        key = "sk-" + ("ab" * 10)
        phone_hits = scan_text("memory", "call " + phone)
        key_hits = scan_text("memory", "prefix " + key)
        self.assertTrue(any(item.rule == "phone_us" for item in phone_hits))
        self.assertTrue(any(item.rule == "openai_style_key" for item in key_hits))


if __name__ == "__main__":
    unittest.main()
