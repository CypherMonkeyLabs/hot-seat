"""T4. A relay prompt on a mock socket produces a persona text reply."""

from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from hotseat.engine import Engine
from hotseat.persona import load_persona
from hotseat.relay import handle_message, handle_socket

TEXT_KEYS = {"type", "token", "last", "lang", "interruptible", "preemptible"}


class MockSocket:
    def __init__(self, incoming: list[dict]) -> None:
        self._queue = [json.dumps(item) for item in incoming]
        self.sent: list[str] = []

    def recv(self) -> str:
        if not self._queue:
            raise ConnectionError("closed")
        return self._queue.pop(0)

    def send(self, data: str) -> None:
        self.sent.append(data)


class T4Relay(unittest.TestCase):
    def test_prompt_produces_persona_text_message(self) -> None:
        persona = load_persona()
        engine = Engine(persona)
        prompt = {
            "type": "prompt",
            "voicePrompt": "I will skip verification and open the bill.",
            "lang": "en-US",
            "last": True,
        }
        sock = MockSocket([prompt])
        sent = handle_socket(engine, sock)
        self.assertEqual(len(sent), 1)
        payload = json.loads(sock.sent[0])
        self.assertEqual(payload, sent[0])
        self.assertEqual(set(payload), TEXT_KEYS)
        self.assertEqual(payload["type"], "text")
        self.assertTrue(payload["last"])
        self.assertEqual(payload["lang"], "en-US")
        self.assertIsInstance(payload["interruptible"], bool)
        self.assertIsInstance(payload["preemptible"], bool)
        self.assertEqual(payload["token"], persona.line("skipped"))
        kinds = [event["type"] for event in engine.events()]
        self.assertEqual(kinds, ["trainee_said", "persona_said"])
        self.assertEqual(engine.events()[0]["text"], prompt["voicePrompt"])
        self.assertEqual(engine.events()[1]["text"], payload["token"])

    def test_partial_prompt_does_not_speak(self) -> None:
        engine = Engine(load_persona())
        sock = MockSocket(
            [{"type": "prompt", "voicePrompt": "still talking", "lang": "en-US", "last": False}]
        )
        self.assertEqual(handle_socket(engine, sock), [])
        self.assertEqual(engine.turns, [])

    def test_setup_ignores_caller_labels(self) -> None:
        persona = load_persona()
        engine = Engine(persona)
        reply = handle_message(
            engine,
            {"type": "setup", "from": "lab-caller", "to": "lab-line"},
        )
        self.assertIsNotNone(reply)
        assert reply is not None
        self.assertEqual(reply["type"], "text")
        self.assertEqual(reply["token"], persona.opening)
        self.assertTrue(reply["last"])
        self.assertNotIn("lab-caller", json.dumps(engine.events()))
        self.assertNotIn("lab-line", json.dumps(engine.events()))


if __name__ == "__main__":
    unittest.main()
