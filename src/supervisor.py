"""supervisor.py -- role 11 of docs/ROLES.md: watch that every part of the engine is alive, on time and not blind, and say so.

Founder, 23 Dec 2026: 'The supervisor's first form. approved.' The first form is one report: which part ran, which did not, and since when.
Why it exists: the daily block ran on 0 of the 13 days from 6 to 18 Dec, the listener held no item for a week, the fast rules lost four events,
and nothing told anybody. Registered in TRACK 3.161. It reads files only; it asks no model and costs nothing.

    python -m src.supervisor report      # the morning line: first line of the daily block -> docs/SUPERVISOR.md

The Gemini watcher (Window 4) also calls `alarm()` every half hour and puts a notice on the screen when the listener is off during New York's
hours. Limit: when the laptop sleeps, the supervisor sleeps too; the report then shows the gap afterwards, it cannot prevent it.
"""
from __future__ import annotations
import argparse, csv, json, os, subprocess
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

NY = ZoneInfo("America/New_York"); TPE = ZoneInfo("Asia/Taipei"); LIVE = Path("data_provenance/live"); G = Path("data_provenance/gemini"); DOC = Path("docs/SUPERVISOR.md")
BAD = ("OFF", "LATE", "NOT SET", "possibly BLIND", "REFUSED", "NO NETWORK", "BEHIND")
KEYS = [("FRED_API_KEY", "rule SS-2b cannot be checked without it"), ("GEMINI_API_KEY", "the Gemini watcher cannot ask without it"), ("SEC_CONTACT", "SEC filings cannot be read without it"), ("ANTHROPIC_API_KEY", "the reader cannot score without it")]


def _t(raw):
    try: t = datetime.fromisoformat(str(raw).strip().replace("Z", "+00:00"))
    except Exception: return None
    return t if t.tzinfo else t.replace(tzinfo=timezone.utc)


def _ago(t, now) -> str:
    if t is None: return "never"
    s = (now - t).total_seconds()
    return f"{s / 60:.0f} minutes ago" if s < 5400 else f"{s / 3600:.0f} hours ago" if s < 2 * 86400 else f"{s / 86400:.0f} days ago"


def _newest(p: Path, key: str = "seen"):
    if not p.exists(): return None
    best = None
    for ln in p.read_text(encoding="utf-8", errors="replace").splitlines()[-400:]:
        try: t = _t(json.loads(ln).get(key))
        except Exception: t = None
        if t and (best is None or t > best): best = t
    return best


def _beat():
    """(start, last) of the listener's current stretch of passes"""
    for p in [LIVE / "heartbeat.json"] + sorted(LIVE.glob("*beat*.json")):
        try: st = json.loads(p.read_text()); a, b = _t(st.get("start")), _t(st.get("last"))
        except Exception: continue
        if b: return a or b, b
    return None, None


def _coverage(now, k: int = 5) -> list:
    """the share of each of the last k regular sessions (09:30 to 16:00 New York, weekdays) during which the listener ran"""
    S = []; a, b = _beat()
    if a and b: S.append((a, b))
    up = LIVE / "uptime.csv"
    if up.exists():
        with up.open(newline="") as f:
            for r in csv.DictReader(f):
                x, y = _t(r.get("start_utc")), _t(r.get("end_utc"))
                if x and y: S.append((x, y))
    out = []; d = now.astimezone(NY).date()
    while len(out) < k:
        if d.weekday() < 5:
            o = datetime(d.year, d.month, d.day, 9, 30, tzinfo=NY); c = datetime(d.year, d.month, d.day, 16, 0, tzinfo=NY)
            if o <= now:
                e = min(c, now); tot = (e - o).total_seconds(); ran = sum(max(0.0, (min(y, e) - max(x, o)).total_seconds()) for x, y in S)
                out.append((d, min(100.0, ran / tot * 100) if tot > 0 else 0.0, e < c))
        d -= timedelta(days=1)
    return out


def status(now=None) -> list:
    now = now or datetime.now(timezone.utc); R = []; ny = now.astimezone(NY); _a, hb = _beat(); fresh = hb is not None and (now - hb).total_seconds() <= 180
    R.append(("Listener (Window 1)", _ago(hb, now), "OK" if fresh else "OFF", "" if fresh else "no pass since " + (f"{hb.astimezone(TPE):%d %b %H:%M} Taipei" if hb else "ever")))
    ev = _newest(LIVE / "events.jsonl"); R.append(("  its newest item of a watched company", _ago(ev, now), "", f"seen {ev.astimezone(NY):%d %b %H:%M} New York" if ev else ""))
    w = _newest(LIVE / "market_wire.jsonl"); pr = _newest(Path("data_provenance/press_wire/raw/press.jsonl")); nw = max([x for x in (w, pr) if x] or [None], key=lambda x: x or now) if (w or pr) else None
    blind = fresh and nw is not None and (now - nw).total_seconds() > 2 * 3600 and ny.weekday() < 5 and 7 <= ny.hour < 18      # alive but nothing collected: the state of 9 to 10 Dec and of 21 to 22 Dec
    R.append(("  its newest item of the market-wide wire", _ago(w, now), "", "")); R.append(("  its newest item of the press file", _ago(pr, now), "possibly BLIND" if blind else "", "the listener passes but has collected nothing for 2 hours in New York's working day" if blind else ""))
    pb = None; off = {}
    try: pb = _t(json.loads(Path("data_provenance/press_index/beat.json").read_text()).get("last"))
    except Exception: pass
    try: off = json.loads((G / "off.json").read_text())
    except Exception: pass
    if pb is not None or off:      # 29 Dec 2026 (TRACK 3.173): Window 4 runs the free press index watcher; it keeps the network log and the listener-off notice
        pok = pb is not None and (now - pb).total_seconds() <= 600; R.append(("Press index watcher (Window 4, free)", _ago(pb, now), "OK" if pok else "OFF", "" if pok else "not started yet: caffeinate -dims python -m src.press_index watch" if pb is None else "no pass since " + f"{pb.astimezone(TPE):%d %b %H:%M} Taipei"))
    if off: R.append(("Gemini (paid)", "", "", "switched off on purpose since " + str(off.get("since", "?")) + ": " + str(off.get("why", ""))[:110]))
    else:
        gb = None
        try: gb = _t(json.loads((G / "beat.json").read_text()).get("last"))
        except Exception: pass
        gok = gb is not None and (now - gb).total_seconds() <= 600; R.append(("Gemini watcher (Window 4)", _ago(gb, now), "OK" if gok else "OFF", "" if gok else "not started yet" if gb is None else "no pass since " + f"{gb.astimezone(TPE):%d %b %H:%M} Taipei"))
        ga = _newest(G / "asks.jsonl", "at"); A = []
        if (G / "asks.jsonl").exists():
            for ln in (G / "asks.jsonl").read_text(encoding="utf-8", errors="replace").splitlines()[-400:]:
                try: A.append(json.loads(ln))
                except Exception: pass
        good = [a for a in A if not a.get("error")]; tail = A[-10:]; allbad = bool(tail) and all(a.get("error") for a in tail); refused = allbad and any("429" in str(a.get("error")) or "403" in str(a.get("error")) for a in tail)
        R.append(("  its newest question to Gemini", _ago(ga, now), "REFUSED" if refused else "NO NETWORK" if allbad else "", (f"Google refused its last {len(tail)} questions (the key's plan or spend cap does not allow the search tool): run python -m src.gemini_watch diagnose" if refused else f"its last {len(tail)} questions could not reach Google" if allbad else "")))
        R.append(("  its newest ANSWER from Gemini", _ago(_t(good[-1].get("at")) if good else None, now), "", f"{len(good)} of its last {len(A)} questions were answered" if A else ""))
    try: c = subprocess.run(["git", "log", "-1", "--format=%cI|%s"], capture_output=True, text=True, timeout=30).stdout.strip().split("|", 1); ct = _t(c[0]); subj = c[1] if len(c) > 1 else ""
    except Exception: ct = None; subj = ""
    late = ct is None or (now - ct).total_seconds() > 26 * 3600; R.append(("Daily block (last commit)", _ago(ct, now), "LATE" if late else "OK", ("the block has not run for more than a day; last: " if late else "") + subj[:60]))
    try:      # 24 Dec 2026 (TRACK 3.165): the sell-off check says which session its prices reached and which one the calendar expected
        C = json.loads(Path("processed/selloff_rules_card.json").read_text()); lc = str(C.get("last_close", "")); ec = str(C.get("expected_close", "")); cb = bool(ec) and lc < ec
        R.append(("Sell-off check: newest session in its prices", lc, "BEHIND" if cb else "OK" if ec else "", f"the last finished session at that check was {ec}: the days after {lc} were not tested; run python -m src.selloff_live daily" if cb else ""))
    except Exception: pass
    sl = None; ch = LIVE / "seal_chain.jsonl"
    if ch.exists():
        try: sl = _t(json.loads(ch.read_text().strip().splitlines()[-1]).get("utc"))
        except Exception: pass
    R.append(("Seal of the forward records", _ago(sl, now), "LATE" if sl is None or (now - sl).total_seconds() > 26 * 3600 else "OK", ""))
    for k, why in KEYS: R.append((f"Key {k} in this window", "", "set" if os.environ.get(k, "").strip() else "NOT SET", "" if os.environ.get(k, "").strip() else why))
    return R


def blind_spells(now, days: int = 7, hours: float = 6.0) -> list:
    """stretches in which the listener was passing but collected nothing at all: gaps of 6 hours or more between two collected items that began on a working day"""
    seen = []
    for p in (LIVE / "market_wire.jsonl", Path("data_provenance/press_wire/raw/press.jsonl"), LIVE / "events.jsonl"):
        if p.exists():
            for ln in p.read_text(encoding="utf-8", errors="replace").splitlines()[-4000:]:
                try: x = _t(json.loads(ln).get("seen"))
                except Exception: x = None
                if x and (now - x).days <= days: seen.append(x)
    seen = sorted(set(seen)) + [now]; S = []; a, b = _beat()
    if a and b: S.append((a, b))
    up = LIVE / "uptime.csv"
    if up.exists():
        with up.open(newline="") as f:
            for r in csv.DictReader(f):
                x, y = _t(r.get("start_utc")), _t(r.get("end_utc"))
                if x and y: S.append((x, y))
    out = []
    for x, y in zip(seen, seen[1:]):
        g = (y - x).total_seconds(); s0 = x.astimezone(NY)
        if g < hours * 3600 or s0.weekday() > 4 or (s0.weekday() == 4 and s0.hour >= 12): continue
        ran = sum(max(0.0, (min(e, y) - max(s, x)).total_seconds()) for s, e in S)
        if ran >= 0.5 * g: out.append((x, y, g / 3600.0, ran / g * 100))
    return sorted(out, key=lambda z: -z[2])[:5]


def net_down(now, days: int = 7) -> list:
    """stretches without a network, as the Gemini watcher wrote them down (it tries to find an internet address on every pass)"""
    p = G / "network.csv"; out = []; start = None
    if not p.exists(): return out
    for ln in p.read_text().splitlines():
        x = ln.split(","); t = _t(x[0]) if x else None
        if t is None or len(x) < 2: continue
        if x[1].strip() == "down" and start is None: start = t
        elif x[1].strip() == "up" and start is not None: out.append((start, t)); start = None
    if start is not None: out.append((start, now))
    return [(a, b, (b - a).total_seconds() / 3600.0) for a, b in out if (now - b).days <= days and (b - a).total_seconds() >= 120]


def alarm() -> list:
    """for the Gemini watcher: the problems worth a notice on the screen right now"""
    now = datetime.now(timezone.utc); ny = now.astimezone(NY); out = []
    if ny.weekday() >= 5 or not (4 <= ny.hour < 20): return out
    for part, last, state, note in status(now):
        if part.startswith("Listener") and state == "OFF": out.append(f"the listener is OFF ({note}). Start it in Window 1: caffeinate -i python -m src.news_listener run --poll 15")
        if state == "possibly BLIND": out.append("the listener passes but has collected nothing for 12 hours: check the connection")
    return out


def cmd_report():
    now = datetime.now(timezone.utc); R = status(now); C = _coverage(now); bad = [r for r in R if r[2] in BAD]
    L = ["# The supervisor's report: is every part of the engine alive and on time?", "", f"Made {now.astimezone(TPE):%Y-%m-%d %H:%M} Taipei ({now.astimezone(NY):%Y-%m-%d %H:%M} New York) by `python -m src.supervisor report` (TRACK 3.161; role 11 of `docs/ROLES.md`).", "",
         f"**{len(bad)} problem(s).**" if bad else "**No problem found.**", "", "| part | last sign of life | state | note |", "|---|---|---|---|"] + [f"| {a} | {b} | {'**' + c + '**' if c in BAD else c} | {d} |" for a, b, c, d in R]
    L += ["", "## Did the listener run during New York's trading hours? (09:30 to 16:00, the last five weekdays; holidays are not known to this report)", "", "| session | share of the session with the listener running |", "|---|---|"]
    L += [f"| {d:%a %d %b %Y}{' (still open)' if part else ''} | {p:.0f}% |" for d, p, part in C]
    B = blind_spells(now)
    L += ["", "## Alive but blind: the listener was passing and collected nothing (last 7 days; gaps of 6 hours or more that began on a working day)", "", "| nothing collected from (New York) | to (New York) | hours | share of that time the listener was passing |", "|---|---|---|---|"]
    L += [f"| {x.astimezone(NY):%a %d %b %H:%M} | {y.astimezone(NY):%a %d %b %H:%M} | {h:.0f} | {r:.0f}% |" for x, y, h, r in B] or ["| (none found) | | | |"]
    D = net_down(now)
    L += ["", "## No network: the computer could not find an internet address (last 7 days; written down by the watcher of Window 4 while it runs)", "", "| from (Taipei) | to (Taipei) | hours |", "|---|---|---|"]
    L += [f"| {x.astimezone(TPE):%a %d %b %H:%M} | {y.astimezone(TPE):%a %d %b %H:%M} | {h:.1f} |" for x, y, h in D] or ["| (none written down) | | |"]
    DOC.parent.mkdir(exist_ok=True); DOC.write_text("\n".join(L) + "\n")
    print(f"Supervisor, {now.astimezone(TPE):%d %b %H:%M} Taipei: " + (f"{len(bad)} PROBLEM(S)" if bad else "no problem found") + ".")
    for a, b, c, d in R:
        if c in BAD: print(f"  {c:8s} | {a.strip()} | last: {b or 'n/a'} | {d}")
    print("  listener during the last five sessions' trading hours: " + ", ".join(f"{d:%d %b} {p:.0f}%" for d, p, _x in C))
    for x, y, h, r in B: print(f"  ALIVE BUT BLIND for {h:.0f} hours: nothing collected from {x.astimezone(NY):%a %d %b %H:%M} to {y.astimezone(NY):%a %d %b %H:%M} New York, while the listener was passing {r:.0f}% of that time")
    for x, y, h in D: print(f"  NO NETWORK for {h:.1f} hours: {x.astimezone(TPE):%a %d %b %H:%M} to {y.astimezone(TPE):%a %d %b %H:%M} Taipei")
    print(f"-> {DOC}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("cmd", choices=["report"]); ap.parse_args(); cmd_report()
