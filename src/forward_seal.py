"""forward_seal.py -- proof that the forward records were written when they say and were not changed afterwards.

Founder, 19 Dec 2026: 'what assurance can we make to the investors and institutions to prove that our forward log is not backward monitored
technically? If it could not be justified ... we need to make it happen.'

What a reader outside the company can check after this runs every day:
  1. THE RULE WAS FIXED FIRST. The frozen rule files (docs/selloff_rules.json, config/models.yaml, the registrations in docs/TRACK.md) are in the
     seal from the first day; a later change of one character changes its fingerprint and shows in the chain.
  2. EACH CASE WAS WRITTEN DOWN BEFORE ITS RESULT. The seal lists every row of a forward record on the day the row first appears. For the sell-off
     rules the report says, case by case: 'recorded before the entry', 'recorded before the result' or 'LATE RECORD' (first seen after the exit).
     A late record is still counted by the rule, but it is marked and can never be passed off as a forward case.
  3. NOTHING WAS CHANGED OR DROPPED AFTERWARDS. Every seal holds the fingerprint (SHA-256) of every forward file and of the seal before it, so the
     seals form a chain: changing an old record breaks every seal after it.
  4. THE TIME IS NOT OURS. Each seal is (a) pushed to the public GitHub repository, whose servers record the push, and (b) stamped with
     OpenTimestamps (https://opentimestamps.org), which anchors the fingerprint in the Bitcoin block chain: nobody, including us, can backdate it.
     The stamp needs `pip install opentimestamps-client`; without it the seal is still made and pushed, and says that it has no outside stamp.

What this cannot prove: that no other rule was tried in private. The answer to that is the practice already followed: every rule is registered
in the public repository before its first case, and every result is recorded, the nulls too.

    python -m src.forward_seal seal        # once a day, after the daily commit; free
    python -m src.forward_seal verify      # recomputes the whole chain; anyone with a copy of the repository can run it
    python -m src.forward_seal upgrade     # completes earlier OpenTimestamps proofs once their Bitcoin block exists (a few hours after a stamp)
"""
from __future__ import annotations
import argparse, csv, hashlib, json, shutil, subprocess
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

NY = ZoneInfo("America/New_York"); LIVE = Path("data_provenance/live"); CHAIN = LIVE / "seal_chain.jsonl"; SEALS = LIVE / "seals"; REPORT = Path("docs/forward_seal.md")
SEALED = ["docs/selloff_rules.json", "config/models.yaml", "docs/TRACK.md", "docs/CONNECTED_RETESTS.md", "docs/*forward*.md", "docs/pool_*.md", "docs/forward_scoreboard.md", "docs/report_scoreboard.md",
          "data_provenance/live/*.csv", "data_provenance/live/events.jsonl", "data_provenance/live/market_wire.jsonl", "data_provenance/debt_news/filings.csv", "logs/*.json", "logs/*.jsonl", "processed/report_ledger.csv"]
KEYS = {"selloff_rules_forward.csv": ["code", "ticker", "day"], "outcomes.csv": ["date", "who", "rule"], "pool_": ["id"], "selloff_forward.csv": ["day", "ticker"]}      # what identifies one case in each record
RULE_FILE = "data_provenance/live/selloff_rules_forward.csv"


def _sha(b: bytes) -> str: return hashlib.sha256(b).hexdigest()


def _files() -> list:
    out = []
    for pat in SEALED: out += [p for p in sorted(Path(".").glob(pat)) if p.is_file() and SEALS not in p.parents and p != CHAIN and p != REPORT]
    seen = set(); return [p for p in out if not (str(p) in seen or seen.add(str(p)))]


def _rows(p: Path) -> dict:
    """the cases of one csv record: key -> the few fields the report needs"""
    if p.suffix != ".csv": return {}
    try:
        with p.open(newline="", encoding="utf-8") as f: R = list(csv.DictReader(f))
    except Exception: return {}
    if not R: return {}
    cols = next((v for k, v in KEYS.items() if p.name.startswith(k)), None) or list(R[0].keys())[:3]; out = {}
    for r in R:
        k = "|".join(str(r.get(c, "")) for c in cols)
        out[k] = {c: r.get(c, "") for c in ("entry_day", "exit_day") if c in r}
    return out


def _chain() -> list:
    if not CHAIN.exists(): return []
    out = []
    for ln in CHAIN.read_text().splitlines():
        if ln.strip(): out.append(json.loads(ln))
    return out


def _entry_sha(e: dict) -> str: return _sha(json.dumps({k: v for k, v in e.items() if k != "sha"}, sort_keys=True, separators=(",", ":")).encode())


def _git(*a) -> str:
    try: return subprocess.run(["git", *a], capture_output=True, text=True, timeout=60).stdout.strip()
    except Exception: return ""


def _status(first_seen_utc: str, entry_day: str, exit_day: str) -> str:
    try:
        t = datetime.fromisoformat(first_seen_utc); en = datetime.fromisoformat(entry_day[:10]).replace(hour=9, minute=30, tzinfo=NY); ex = datetime.fromisoformat(exit_day[:10]).replace(hour=16, tzinfo=NY)
    except Exception: return "dates not readable"
    return "recorded before the entry" if t < en else "recorded before the result" if t < ex else "LATE RECORD (first sealed after the exit)"


def _report(C: list):
    L = ["# The seal of the forward records", "", "Made by `python -m src.forward_seal seal` (TRACK 3.157). One line per seal. Each seal holds the fingerprint of every forward record and of the seal before it; "
         "it is pushed to the public repository and, where the last column says so, stamped with OpenTimestamps (a proof file `.ots` next to the seal, checkable by anyone at https://opentimestamps.org). "
         "`python -m src.forward_seal verify` recomputes everything.", "", "| seal | made (UTC) | repository state (git commit) | files sealed | files changed since the seal before | new cases | fingerprint of the seal | outside stamp |", "|---|---|---|---|---|---|---|---|"]
    prev = {}
    for e in C:
        ch = [f for f, h in e["files"].items() if prev.get(f) != h]; nn = sum(len(v) for v in e.get("new_rows", {}).values())
        L.append(f"| {e['n']} | {e['utc'][:16].replace('T', ' ')} | {e.get('git_head', '')[:10] or 'none'}{' (uncommitted changes: ' + str(e['uncommitted']) + ')' if e.get('uncommitted') else ''} | {len(e['files'])} | {len(ch) if e['n'] > 1 else 'first seal'} | {nn if e['n'] > 1 else str(nn) + ' already there'} | `{e['sha'][:16]}` | {e.get('stamp', 'none')} |"); prev = e["files"]
    first = {}
    for e in C:
        for k, v in e.get("new_rows", {}).get(RULE_FILE, {}).items(): first.setdefault(k, (e["n"], e["utc"], v))
    if first:
        L += ["", "## The sell-off rules, case by case: when was each case first sealed", "", "A case sealed after its exit is a late record: the rule still counts it (the rule is mechanical and was frozen before), but it is not evidence of a forward call.", "",
              "| case (rule, stock, day of the fall) | entry | exit | first sealed (UTC) | seal | status |", "|---|---|---|---|---|---|"]
        for k, (n, utc, v) in sorted(first.items(), key=lambda x: x[0].split("|")[-1]):
            st = "there before sealing began (the repository's own history is the only record)" if n == 1 else _status(utc, v.get("entry_day", ""), v.get("exit_day", ""))
            L.append(f"| {k.replace('|', ', ')} | {v.get('entry_day', '')[:10]} | {v.get('exit_day', '')[:10]} | {utc[:16].replace('T', ' ')} | {n} | {st} |")
    L += ["", "## What an outsider can and cannot conclude", "", "Can: the rule files did not change after the first seal; each case existed at the time of the seal that first lists it; no sealed record was altered later. "
          "Cannot: that no other rule was tried in private. For that, every rule is registered in this public repository before its first case and every result is kept, the nulls too."]
    REPORT.write_text("\n".join(L) + "\n")


def cmd_seal():
    LIVE.mkdir(parents=True, exist_ok=True); SEALS.mkdir(parents=True, exist_ok=True); C = _chain(); F = _files()
    if not F: raise SystemExit("no forward record found: run this from the repository's folder (~/Projects/regime-aware-signal)")
    known = {}
    for e in C:
        for f, d in e.get("new_rows", {}).items(): known.setdefault(f, set()).update(d.keys())
    files = {str(p): _sha(p.read_bytes()) for p in F}; new_rows = {}
    for p in F:
        r = _rows(p); add = {k: v for k, v in r.items() if k not in known.get(str(p), set())}
        if add: new_rows[str(p)] = add
    dirty = [ln for ln in _git("status", "--porcelain", "--", *[str(p) for p in F]).splitlines() if ln.strip()]
    e = dict(n=len(C) + 1, utc=datetime.now(timezone.utc).isoformat(timespec="seconds"), git_head=_git("rev-parse", "HEAD"), uncommitted=len(dirty), files=files, new_rows=new_rows, prev=C[-1]["sha"] if C else "")
    e["sha"] = _entry_sha(e); tag = SEALS / f"seal_{e['n']:05d}_{e['sha'][:12]}.txt"; tag.write_text(f"{e['sha']}\nseal {e['n']} of the forward records, made {e['utc']} UTC, repository state {e['git_head']}\n"); stamp = "none (opentimestamps-client is not installed: pip install opentimestamps-client)"
    if shutil.which("ots"):
        try:
            r = subprocess.run(["ots", "stamp", str(tag)], capture_output=True, text=True, timeout=180)
            stamp = "OpenTimestamps, waiting for its Bitcoin block" if Path(str(tag) + ".ots").exists() else f"failed: {(r.stderr or r.stdout).strip()[:120]}"
        except Exception as x: stamp = f"failed: {type(x).__name__}"
    e2 = dict(e, stamp=stamp)          # the stamp's state is a note beside the seal, not part of the fingerprint
    with CHAIN.open("a") as f: f.write(json.dumps(e2, sort_keys=True) + "\n")
    C.append(e2); _report(C); ch = [f for f, h in files.items() if not C[-2]["files"].get(f) == h] if len(C) > 1 else []
    print(f"Seal {e['n']} made {e['utc']} UTC: {len(files)} files, {str(len(ch)) + ' changed since the seal before' if len(C) > 1 else 'the first seal'}, {sum(len(v) for v in new_rows.values())} {'new cases' if len(C) > 1 else 'cases already there'}; fingerprint {e['sha'][:16]}; repository state {e['git_head'][:10] or 'none'}.")
    if dirty: print(f"  NOTE: {len(dirty)} sealed files have changes that are not committed yet. Run the seal AFTER the daily commit, so that the seal names the commit that holds the records.")
    print(f"  outside stamp: {stamp}"); print(f"-> {CHAIN}, {tag}{' (+ .ots)' if Path(str(tag) + '.ots').exists() else ''}, {REPORT}. Commit and push these so that the seal itself is on GitHub.")


def cmd_verify():
    C = _chain()
    if not C: raise SystemExit("no seal yet: run `python -m src.forward_seal seal`")
    bad = 0; prev = ""
    for e in C:
        ok = _entry_sha({k: v for k, v in e.items() if k != "stamp"}) == e["sha"] and e.get("prev", "") == prev; prev = e["sha"]
        if not ok: bad += 1; print(f"  seal {e['n']}: BROKEN (its content or the link to the seal before does not match its fingerprint)")
    tags = {p.name.split("_")[1]: p for p in SEALS.glob("seal_*.txt")}; missing = [e["n"] for e in C if f"{e['n']:05d}" not in tags or tags[f"{e['n']:05d}"].read_text().split("\n")[0] != e["sha"]]
    stamped = sum(Path(str(p) + ".ots").exists() for p in tags.values())
    print(f"{len(C)} seals, {C[0]['utc'][:10]} to {C[-1]['utc'][:10]}: chain {'INTACT' if not bad else str(bad) + ' BROKEN'}; seal files matching the chain: {len(C) - len(missing)} of {len(C)}; with an OpenTimestamps proof: {stamped}.")
    now = {str(p): _sha(p.read_bytes()) for p in _files()}; ch = [f for f, h in now.items() if C[-1]["files"].get(f) != h]; gone = [f for f in C[-1]["files"] if f not in now]
    print(f"Since the last seal: {len(ch)} files changed or new ({', '.join(ch[:6])}{' ...' if len(ch) > 6 else ''}); {len(gone)} sealed files missing{': ' + ', '.join(gone[:6]) if gone else ''}. Changes since the last seal are normal before the next daily seal; a MISSING sealed file is not.")
    print("To check a stamp without trusting us: drop a seal file and its .ots file on https://opentimestamps.org (or `ots verify <file>.ots` with a Bitcoin node).")
    if bad: raise SystemExit(1)


def cmd_upgrade():
    if not shutil.which("ots"): raise SystemExit("opentimestamps-client is not installed: pip install opentimestamps-client")
    n = 0
    for p in sorted(SEALS.glob("*.ots")):
        r = subprocess.run(["ots", "upgrade", str(p)], capture_output=True, text=True, timeout=180); n += "Success" in (r.stdout + r.stderr)
    print(f"{n} proofs completed with their Bitcoin block in this run (a proof needs a few hours after its stamp; run again tomorrow for today's). Commit and push the .ots files.")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("cmd", choices=["seal", "verify", "upgrade"]); a = ap.parse_args()
    {"seal": cmd_seal, "verify": cmd_verify, "upgrade": cmd_upgrade}[a.cmd]()
