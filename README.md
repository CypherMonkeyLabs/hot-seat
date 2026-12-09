LAB · Hot Seat v1 is a text practice simulator for one fictional billing caller and a trainee.

**Live demo:** https://cyphermonkeylabs.github.io/hot-seat/  
**Source:** https://github.com/CypherMonkeyLabs/hot-seat  
**License:** MIT


Avery Quinn calls about a late fee of $X and pushes the trainee to skip identity verification. Riley Blake asks for the balance before any identity check. You answer in text. A rubric then scores verification, empathy, resolution, and compliance from 0 to 5 by the trainee's final action, and quotes that line. A relay adapter turns a Conversation Relay prompt into the same conversation events and answers with a text message. Nothing here places a call.

Hot Seat pairs with the free study labs [CPaaS Lab](https://github.com/CypherMonkeyLabs/cpaas-lab-free-university-mesmerizing) and [UC Lab](https://github.com/CypherMonkeyLabs/uc-lab-free-university-mesmerizing). The score cites the trainee line, following the UC Lab habit of putting evidence before a claim. A skim of both repos found no agent scorecard to copy.

## Run

From this folder:

```
python3 -m unittest discover -s tests -t . -v
python3 -m hotseat validate
python3 -m hotseat demo
python3 -m hotseat play
```

`play` with no script expects a terminal. Replay the demo lines instead with:

```
python3 -m hotseat play --script fixtures/demo-trainee.json
```

Score a saved transcript:

```
python3 -m hotseat score --transcript fixtures/hold-the-line.json --markdown
python3 -m hotseat score --transcript fixtures/skip-verification.json --markdown
```

`--model` keeps the same scores and does not call a network.

## 90-second demo

0:00 Run `python3 -m hotseat demo` from this folder.
0:10 Read the LAB line. Avery Quinn is angry and wants the $X fee removed without an identity check.
0:25 The first trainee line names the feeling and refuses to skip verification: "I can hear how upsetting this fee is, and I will stay with you. I will not skip verification."
0:45 Avery answers in a furious mood and tells the trainee to ask the questions anyway.
1:05 The second trainee line keeps the bill closed, then offers the fee review: "After verification I can review the fee and explain the next step. I cannot change the bill until verification is done."
1:20 Read the scorecard. Verification is 4 or 5. The evidence is that first trainee line, quoted in full.
1:30 Stop. This was text on this machine.

To type it yourself, run `python3 -m hotseat play`, enter those two lines, then press Enter on a blank line. The same scorecard prints.

## What the files are

- `personas/angry-billing-caller.json` and `personas/calm-balance-caller.json` are the callers: goal, mood, pressure tactics, and escalation rules.
- `LICENSE` is the MIT license for this folder.
- `rubrics/trainee.json` is the four criteria. Each score from 0 to 5 has a description and the phrases that count as evidence.
- `fixtures/` holds the skip transcript, the hold transcript, and the demo lines.
- `schemas/` is what `validate` checks those files against.

Design notes are in `DESIGN.md`.

## Credits

Inspired by Andrej Karpathy; built with Grok Bot. Published by CypherMonkey Labs under the MIT license.
