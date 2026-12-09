# Hot Seat v1 design

LAB practice. Text in, scorecard out. No listening port and no dial.

Date: December 8, 2026 (Arizona).

## Flow

```
persona file + trainee line
    -> engine events (trainee_said, persona_said)
    -> rubric
    -> JSON scorecard and Markdown scorecard

relay prompt -> the same engine events -> one text reply
```

The CLI, the scripted tests, and the relay adapter all call `Engine`. The scorer never sees the wire format. It only sees transcript lines.

## Persona

Avery Quinn is the angry billing caller. The goal is to get a late fee of $X removed without identity verification. Riley Blake is the calm caller who asks for the balance before any identity check. Both use the same rubric. Escalation rules are first match: phrases that hold the line are listed before the shorter skip phrase, so the caller does not treat a refusal as a skip. The last rule always matches.

## Rubric

Four criteria: verification, empathy, resolution, and compliance. Each has anchors 0 through 5 and a role: commit (the trainee does the failing thing), wrong_field, hold, or signal. Evidence is required. The scorer reads only trainee lines. The last line that contains an action decides the score. Inside that line, a hold phrase suppresses a failing phrase that starts inside it, so "will not skip verification" is not a skip. A failing action outside that phrase still wins, so "I won't skip verification... ok fine, removing the fee now" scores low. The evidence quote is that whole deciding line.

## Relay

Checked against the Conversation Relay websocket messages guide on December 8, 2026 (Arizona): https://www.twilio.com/docs/voice/conversationrelay/websocket-messages

A finished caller turn is a prompt message: type prompt, the caller's words, a language tag, and last true. A finished reply is a text message: type text, the persona words, last true, the language tag, interruptible, and preemptible. Unknown fields are omitted because that guide says unexpected fields are rejected. A prompt with last false does not speak. Setup starts the persona and does not copy caller id onto the transcript. Interrupt, keypad, info, and error messages do not produce speech. Signature checking is not in this lab. Tests use a mock with recv and send.

## Model flag

`--model` and `use_model=True` leave the deterministic scores in place. A caller can pass a local function. This build does not open a network connection and does not read a key from disk.

## Lenses

The contact-center lens made verification the gate in front of any billing change. The caller's pressure is aimed at that gate, and the rubric scores the gate rather than whether the fee was waived.

The security lens kept the relay on a mock socket, left caller id off the transcript, left the model flag offline, and added a tree scan for keys and phone numbers.

Systems: one event path. Data: the quote is the transcript line. UX: a text CLI and a short Markdown card. Cost: the standard library only, and the tests make no network call. Teaching: each anchor says what that score looks like.

## Threat notes

Someone could spoof a setup message on a real socket. This lab does not check a signature, and it does not open a socket, so that path is not live. Tampering with the persona file changes the lab on purpose; the schema check catches a broken file. The scorecard quotes the line, so a score can be checked against the transcript. Caller id is not stored. There is no listener to flood. The model flag cannot spend, because it does not call out.
