"""Map Conversation Relay messages onto the conversation engine.

A prompt with last true becomes a trainee line. The persona reply is one
text message with last true. Partial prompts do not speak. Caller id on a
setup message is ignored. This module does not open a port and does not
check a signature. Tests pass an object with recv and send.
"""

from __future__ import annotations

import json
from typing import Any, Protocol

from hotseat.engine import Engine


class RelaySocket(Protocol):
    def recv(self) -> str: ...

    def send(self, data: str) -> None: ...


def text_message(speech: str, lang: str = "en-US") -> dict[str, Any]:
    return {
        "type": "text",
        "token": speech,
        "last": True,
        "lang": lang,
        "interruptible": True,
        "preemptible": False,
    }


def handle_message(engine: Engine, message: dict[str, Any]) -> dict[str, Any] | None:
    kind = message.get("type")
    if kind == "setup":
        opening = engine.start()
        return text_message(opening.text)
    if kind == "prompt":
        return _prompt(engine, message)
    if kind == "interrupt":
        engine.note_interrupt(str(message.get("utteranceUntilInterrupt") or ""))
        return None
    if kind == "dtmf":
        return None
    if kind == "error":
        engine.note_error(str(message.get("description") or ""))
        return None
    if kind == "info":
        return None
    return None


def handle_socket(engine: Engine, sock: RelaySocket) -> list[dict[str, Any]]:
    sent: list[dict[str, Any]] = []
    while True:
        try:
            raw = sock.recv()
        except (ConnectionError, EOFError):
            break
        message = json.loads(raw)
        if not isinstance(message, dict):
            continue
        reply = handle_message(engine, message)
        if reply is None:
            continue
        sock.send(json.dumps(reply))
        sent.append(reply)
    return sent


def _prompt(engine: Engine, message: dict[str, Any]) -> dict[str, Any] | None:
    if message.get("last") is False:
        return None
    spoken = message.get("voicePrompt")
    if not isinstance(spoken, str) or not spoken.strip():
        return None
    reply = engine.hear_trainee(spoken)
    lang = message.get("lang")
    if not isinstance(lang, str) or not lang:
        lang = "en-US"
    return text_message(reply.text, lang=lang)
