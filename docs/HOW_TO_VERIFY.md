# How to check our forward records yourself

For a reader outside the company: a customer in a trial, an investor, an examiner. The main checks need none of our software: only `git`, a SHA-256 tool (`shasum`) and public prices.

## What a forward record is here

A rule is written down and frozen first. From that day every event that meets the rule is written into a record before its result is known. The result is computed later from public prices. A rule's verdict is fixed in advance too (for example: at 30 separate days).

## What you can check, and how

Get the repository first: `git clone https://github.com/Wei-TingHsu/regime-aware-signal` and `cd regime-aware-signal`.

| what you want to know | how to check it |
|---|---|
| The rule existed before its cases | The registration is a numbered section of `docs/TRACK.md`; the frozen rule file (for the sell-off rules: `docs/selloff_rules.json`) is in the first seal. `git log --follow docs/selloff_rules.json` shows every later change; there should be none. |
| A case was on record before its entry | `docs/forward_seal.md` lists each case with the seal that first holds it and its status. The seal's line in `data_provenance/live/seal_chain.jsonl` names a git commit and gives one fingerprint per file. Recompute it: `git show <commit>:data_provenance/live/selloff_rules_forward.csv \| shasum -a 256` must give the fingerprint in that line, and `git show <commit>:data_provenance/live/selloff_rules_forward.csv \| grep <stock>` shows the case in that version. |
| When the seal was made | Next to each seal text in `data_provenance/live/seals/` is a proof file ending in `.ots`. Drop the seal text and its `.ots` on https://opentimestamps.org: it names the Bitcoin block that holds the seal's fingerprint, and the block's time. Nobody controls that time. A proof is complete a few hours after the seal. |
| Nothing was changed later | Each line of `seal_chain.jsonl` holds the fingerprint of the line before, so changing an old record breaks every later seal. `python3 -m src.forward_seal verify` recomputes the chain and every seal from its own commit; it uses Python's standard library only and is about 200 lines, so you can read it first. |
| The result is right | Results use public prices: the open of the entry day and the close of the exit day, with the cost written at the top of each record. Recompute any case from any price source. |
| The failed rules are there too | `docs/TRACK.md` numbers every registration, every prior and every verdict in order; `docs/CONNECTED_RETESTS.md`, section 4, lists every test with its result, the ones that found nothing included. |

## What these checks cannot show

- **That no other rule was tried in private.** No time-stamp can show this, for any seller. What we do about it: one public repository, every rule registered before its first case and numbered in order, every result kept.
- **That a real order would have been filled at the recorded price.** The records use the official open and close and a stated cost. No real money was traded unless a record says so.
- **Cases recorded late.** A case first sealed after its exit is marked `LATE RECORD`. Sealing began on 19 Dec 2026; older cases are marked 'there before sealing began' and rest on the repository's own history.
- **The rules that trade within the hour.** Their clock is not yet stamped to the second.

## The check that needs no trust in us

Take the signals live. In a trial every new case is sent to your own address when it is recorded, before its entry; your own systems stamp the arrival. After the trial you compare what you received with public prices. (The delivery is set up on request; it is not built as of 19 Dec 2026.)
