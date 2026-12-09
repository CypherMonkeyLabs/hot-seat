"""Conversation engine shared by the scripted tests, the CLI, and the relay."""

from __future__ import annotations

from dataclasses import dataclass

from hotseat.persona import Persona


@dataclass(frozen=True)
class Turn:
    index: int
    speaker: str
    text: str
    mood: str


class Engine:
    def __init__(self, persona: Persona) -> None:
        self.persona = persona
        self.mood = persona.mood
        self.turns: list[Turn] = []
        self.started = False
        self.last_rule_id = ""
        self.notes: list[dict[str, str]] = []

    def start(self) -> Turn:
        if self.started:
            return self.turns[0]
        self.started = True
        return self._append("persona", self.persona.opening)

    def hear_trainee(self, text: str) -> Turn:
        cleaned = text.strip()
        if not cleaned:
            raise ValueError("empty trainee line")
        self._append("trainee", cleaned)
        rule = self._match(cleaned)
        self.mood = rule.mood_after
        self.last_rule_id = rule.id
        return self._append("persona", self.persona.line(rule.say))

    def note_interrupt(self, utterance: str) -> None:
        self.notes.append({"type": "interrupt", "text": utterance})

    def note_error(self, description: str) -> None:
        self.notes.append({"type": "relay_error", "text": description})

    def events(self) -> list[dict[str, object]]:
        mapped: list[dict[str, object]] = []
        for turn in self.turns:
            kind = "persona_said" if turn.speaker == "persona" else "trainee_said"
            mapped.append(
                {
                    "type": kind,
                    "speaker": turn.speaker,
                    "text": turn.text,
                    "turn": turn.index,
                    "mood": turn.mood,
                }
            )
        return mapped

    def _match(self, text: str):
        # First match wins. Hold phrases are listed before the shorter skip
        # phrase so "will not skip verification" is not treated as a skip.
        folded = text.casefold()
        for rule in self.persona.rules:
            if rule.always:
                return rule
            if any(phrase.casefold() in folded for phrase in rule.trainee_matches_any):
                return rule
        raise RuntimeError("no escalation rule matched")

    def _append(self, speaker: str, text: str) -> Turn:
        turn = Turn(index=len(self.turns) + 1, speaker=speaker, text=text, mood=self.mood)
        self.turns.append(turn)
        return turn


def run_script(persona: Persona, trainee_lines: list[str]) -> Engine:
    engine = Engine(persona)
    engine.start()
    for line in trainee_lines:
        engine.hear_trainee(line)
    return engine
