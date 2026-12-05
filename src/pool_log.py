"""pool_log.py -- the forward log of the addition and subtraction pool, first version, on NVIDIA (TRACK 3.155).

The founder's plan (`claude/pool_plan.md`, 24 Nov 2026) in one line: good news adds to a pool, bad news subtracts from it; every item enters the pool
THE MOMENT IT IS RELEASED, not when the chart confirms anything; and there are two pools -- ADDITION, everything up to the stock's highest price ever, and
SUBTRACTION, everything taken away since that high.

This first version needs no Anthropic credit. For every news item about the stock it records:
  WHEN      the minute it was released, and the first session whose close comes after it (news after 16:00 New York or on a closed day belongs to the next session).
  SIDE      addition or subtraction. From the engine's own-stock score when the item was read live (|score| of 0.1 or more); from the hand-entered direction for
            items the listener could not see (press stories); otherwise 'not valued' -- listed, counted, in neither pool.
  EFFECT    the market's own measure (measure 1 of the plan's Part 2): the stock's move from the last close before the item to the first close after it,
            MINUS the move of the chip-sector fund (SMH) over the same days; and the same over three sessions. The stock's raw move is kept beside it, because
            for news about the whole AI group the sector fund falls too and the difference hides the effect.
  SHARED    how many items fall on the same session. One day's move cannot be split between them from daily prices: it is recorded for each and marked.

FORWARD means: the row was written BEFORE its effect could be measured. Rows about older news are marked 'looked back'. A row, once its effect is filled in, is never changed.

What this version is NOT: it does not value an item through the company's worth (that needs the fact base and paid reading), it does not link an item to the
earlier item it undoes, it uses daily closes (not the minute after the news), and its sides are the engine's reading, not a tested rule. Part 2 of the plan
is Claude's proposal and is not yet confirmed by the founder.

    python -m src.pool_log run        # free; Yahoo daily prices; under a minute. Run it in the daily block.
    Add press stories the listener cannot see as rows of data_provenance/pool/manual_items.csv (the file is created with examples on the first run).
"""
from __future__ import annotations
import argparse, csv, hashlib, json, logging, time
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo
import pandas as pd

NY = ZoneInfo("America/New_York"); TICKER = "NVDA"; NAME = "NVIDIA"; SECTOR = "SMH"; SINCE = "2026-10-01"; MIN_SCORE = 0.1
LIVE = Path("data_provenance/live"); LOG = LIVE / "events.jsonl"; DIR = Path("data_provenance/pool"); MANUAL = DIR / "manual_items.csv"; OUT = LIVE / f"pool_{TICKER}.csv"; DOCS = Path("docs")
COLS = ["id", "released_ny", "session", "origin", "source", "kind", "title", "score", "side", "time_known", "first_logged_ny", "forward", "shared_with", "raw_1", "rel_1", "raw_3", "rel_3", "filled_ny"]
SEED = [      # press stories and spoken statements the listener could not see; each with where the time comes from. direction: 1 adds, -1 subtracts.
    ("2026-11-17 17:00", "On the results call NVIDIA said its 10-Q would be filed 'in the coming weeks', later than its habit (TechCrunch, 18 Nov)", "spoken on a call; press", -1, "no: the hour of the call, not the minute"),
    ("2026-11-23 08:55", "NVIDIA Board Reinstates Jensen Huang as President, CEO and Board Director", "NVIDIA investor feed", 1, "yes: the feed's own stamp"),
    ("2026-11-26 12:00", "Report: NVIDIA told partners to pause server shipments to Malaysia, Singapore, Thailand and Indonesia (Wall Street Journal)", "press", -1, "no: only the day is known; markets were closed for Thanksgiving"),
    ("2026-12-03 21:15", "Report: OpenAI's revenue is about 20% below its internal target (Wall Street Journal) -- news for the whole AI group", "press", -1, "about: the future turned down between 21:00 and 21:30 (PR-1, TRACK 3.154)"),
    ("2026-12-04 08:00", "NVIDIA's 10-Q was not filed by its due date and no late notice had been seen (press of 4 Dec)", "press; nothing was filed", -1, "no: only the morning is known"),
]


def _prices() -> pd.DataFrame:
    import yfinance as yf
    logging.getLogger("yfinance").setLevel(logging.CRITICAL); out = {}
    for t in (TICKER, SECTOR):
        d = None
        for wait in (0, 20, 40):
            if wait: print(f"  Yahoo did not answer for {t}; waiting {wait} seconds and asking again"); time.sleep(wait)
            try:
                d = yf.download(t, start="1999-01-01", interval="1d", progress=False, auto_adjust=True)
                if d is not None and len(d): break
            except Exception: d = None
        if d is None or not len(d): raise SystemExit(f"Yahoo gave no prices for {t} (a refusal, not a delisting). Nothing was written. Try again in some minutes.")
        if isinstance(d.columns, pd.MultiIndex): d.columns = d.columns.get_level_values(0)
        s = d["Close"].dropna(); s.index = pd.DatetimeIndex(s.index).tz_localize(None); out[t] = s
    P = pd.DataFrame(out).dropna(); now = datetime.now(NY)
    if len(P) and P.index[-1].date() == now.date() and now.hour * 60 + now.minute < 16 * 60 + 10: P = P.iloc[:-1]      # today's bar is not finished
    return P


def _session(t_ny: datetime, days: pd.DatetimeIndex):
    """the first session whose close comes after the item: the same day if released before 16:00 on a trading day, else the next trading day. None if that day is not in the prices yet."""
    d = pd.Timestamp(t_ny.date())
    if d in days and (t_ny.hour, t_ny.minute) < (16, 0): return d
    later = days[days > d]; return later[0] if len(later) else None


def _manual() -> list:
    DIR.mkdir(parents=True, exist_ok=True)
    if not MANUAL.exists():
        with MANUAL.open("w", newline="") as f:
            w = csv.writer(f); w.writerow(["released_new_york", "ticker", "title", "source", "direction", "time_known"])
            for r in SEED: w.writerow([r[0], TICKER, r[1], r[2], r[3], r[4]])
        print(f"  {MANUAL}: created with {len(SEED)} press items the listener could not see. Add a row for each new one (direction 1 adds, -1 subtracts, 0 not valued).")
    out = []
    for r in csv.DictReader(MANUAL.open()):
        if (r.get("ticker") or "").strip().upper() != TICKER: continue
        try: t = datetime.strptime(r["released_new_york"].strip(), "%Y-%m-%d %H:%M").replace(tzinfo=NY); dr = int(float(r.get("direction") or 0))
        except Exception: print(f"  (row not understood, left out: {r})"); continue
        out.append(dict(id="hand|" + hashlib.md5((r["released_new_york"] + r["title"]).encode()).hexdigest()[:10], t=t, origin="entered by hand", source=r.get("source", ""), kind="press or spoken", title=r["title"].strip()[:200], score="", side="addition" if dr > 0 else "subtraction" if dr < 0 else "not valued", time_known=r.get("time_known", "")))
    return out


def _listener() -> list:
    if not LOG.exists(): return []
    last = {}
    for ln in LOG.read_text().splitlines():
        try: d = json.loads(ln)
        except Exception: continue
        if d.get("ticker") != TICKER or d.get("drill") or "(again)" in str(d.get("kind")): continue
        last[str(d.get("id"))] = d      # a later row for the same item (a second reading) replaces the first
    out = []
    for d in last.values():
        try: t = datetime.fromisoformat(str(d.get("published") or d.get("seen")).replace(" ", "T"))
        except Exception: continue
        t = (t if t.tzinfo else t.replace(tzinfo=timezone.utc)).astimezone(NY)
        if t.strftime("%Y-%m-%d") < SINCE: continue
        r = d.get("read") if isinstance(d.get("read"), dict) else None
        try: sc = float(r.get("own_stock")) if r and r.get("own_stock") is not None else None
        except Exception: sc = None
        side = "not valued" if sc is None or abs(sc) < MIN_SCORE else ("addition" if sc > 0 else "subtraction"); title = str(d.get("title", ""))[:200]
        if d.get("flag"): title = "[FLAG] " + str(d["flag"])[:120] + " | " + title; side = "subtraction" if side == "not valued" else side      # a late-filing flag subtracts unless the reading says otherwise
        out.append(dict(id="eng|" + hashlib.md5(str(d.get("id")).encode()).hexdigest()[:10], t=t, origin="read live by the engine", source=str(d.get("source", ""))[:40], kind=str(d.get("kind", "")), title=title, score="" if sc is None else f"{sc:+.2f}", side=side, time_known="yes: the source's own stamp" if d.get("published") else "no: the minute we saw it"))
    return out


def cmd_run():
    P = _prices(); days = P.index; now = datetime.now(NY); stamp = now.strftime("%Y-%m-%d %H:%M"); high_day = P[TICKER].idxmax(); high = float(P[TICKER].max()); last = float(P[TICKER].iloc[-1])
    old = {}
    if OUT.exists():
        for r in csv.DictReader(OUT.open()): old[r["id"]] = r
    items = sorted(_manual() + _listener(), key=lambda x: x["t"]); new = 0
    for it in items:
        if it["id"] in old: continue
        ses = _session(it["t"], days); pending = ses is None      # no close after the item yet: this row is FORWARD
        old[it["id"]] = dict(id=it["id"], released_ny=it["t"].strftime("%Y-%m-%d %H:%M"), session="" if pending else f"{ses:%Y-%m-%d}", origin=it["origin"], source=it["source"], kind=it["kind"], title=it["title"], score=it["score"], side=it["side"],
                             time_known=it["time_known"], first_logged_ny=stamp, forward="yes" if pending else "no (looked back)", shared_with="", raw_1="", rel_1="", raw_3="", rel_3="", filled_ny=""); new += 1
    filled = 0
    for r in old.values():      # fill what can be filled; a filled cell is never touched again
        t = datetime.strptime(r["released_ny"], "%Y-%m-%d %H:%M").replace(tzinfo=NY)
        if not r["session"]:
            ses = _session(t, days)
            if ses is None: continue
            r["session"] = f"{ses:%Y-%m-%d}"
        ses = pd.Timestamp(r["session"]); i = days.get_loc(ses)
        if i == 0: continue
        def mv(j):
            a = P.iloc[i - 1]; b = P.iloc[j]; raw = (b[TICKER] / a[TICKER] - 1) * 100; return raw, raw - (b[SECTOR] / a[SECTOR] - 1) * 100
        if r["raw_1"] == "": raw, rel = mv(i); r["raw_1"], r["rel_1"] = f"{raw:+.2f}", f"{rel:+.2f}"; r["filled_ny"] = stamp; filled += 1
        if r["raw_3"] == "" and i + 2 < len(days): raw, rel = mv(i + 2); r["raw_3"], r["rel_3"] = f"{raw:+.2f}", f"{rel:+.2f}"
    by = {}
    for r in old.values():
        if r["session"] and r["side"] != "not valued": by.setdefault(r["session"], []).append(r["id"])
    for r in old.values(): r["shared_with"] = str(len(by.get(r["session"], [])) - 1) if r["session"] and r["side"] != "not valued" else ""
    rows = sorted(old.values(), key=lambda r: r["released_ny"]); LIVE.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLS); w.writeheader(); w.writerows(rows)
    # ---- the two pools (plan, point 14): ADDITION = up to the highest close ever; since the high: what was SUBTRACTED and what was added back
    fl = lambda v: float(v) if v not in ("", None) else None
    def tot(rs):      # one session's move counted once, however many items share it
        seen = set(); s = 0.0
        for r in rs:
            if r["session"] in seen or fl(r["rel_1"]) is None: continue
            seen.add(r["session"]); s += fl(r["rel_1"])
        return s
    val = [r for r in rows if r["side"] != "not valued"]; before = [r for r in val if r["session"] and pd.Timestamp(r["session"]) <= high_day]; since = [r for r in val if not r["session"] or pd.Timestamp(r["session"]) > high_day]
    sub = [r for r in since if r["side"] == "subtraction"]; add = [r for r in since if r["side"] == "addition"]; nv = [r for r in rows if r["side"] == "not valued"]; pend = [r for r in rows if r["raw_1"] == ""]
    def line(r): return f"| {r['released_ny']} | {r['title'][:110].replace('|', '/')} | {r['source'][:30]} | {r['score'] or 'by hand'} | {r['session'] or 'waiting'} | {r['rel_1'] or 'waiting'} | {r['raw_1'] or 'waiting'} | {r['rel_3'] or 'waiting'} | {r['shared_with'] or '0'} | {r['forward']} |"
    H = ["| released (New York) | item | source | engine's score | session | stock minus chip fund, 1 session, % | stock alone, 1 session, % | stock minus chip fund, 3 sessions, % | other items that session | forward? |", "|---|---|---|---|---|---|---|---|---|---|"]
    L = [f"# The addition and subtraction pool of {NAME} ({TICKER}): forward log, first version", "", f"Run {stamp} New York. Method fixed in TRACK 3.155. Each news item enters the moment it is released. Its effect is the market's own measure: {TICKER}'s move from the last close before the item to the first close after it, minus the chip-sector fund {SECTOR} over the same days. "
         "Sides come from the engine's own-stock score (or, for press stories the listener cannot see, from the direction entered by hand). 'Forward: yes' = the row was written before its effect could be measured. Nothing here is a tested rule or a trade suggestion.", "",
         f"**Highest close ever: {high:,.2f} on {high_day:%Y-%m-%d}. Last close: {last:,.2f} ({(last / high - 1) * 100:+.1f}% from the high).** News archive of this pool starts {SINCE}: older information is not in it.", "",
         f"## SUBTRACTION pool: taken away since the high ({len(sub)} items; their sessions add up to {tot(sub):+.1f}% against the chip fund)", ""] + (H + [line(r) for r in sub] if sub else ["Empty."])
    L += ["", f"## Added back since the high ({len(add)} items; {tot(add):+.1f}% against the chip fund)", ""] + (H + [line(r) for r in add] if add else ["Nothing."])
    L += ["", f"## ADDITION pool: up to the high ({len(before)} items in the archive)", ""] + (H + [line(r) for r in before] if before else ["Nothing in the archive: it starts after the high, or no valued item falls before it."])
    L += ["", f"## Not valued ({len(nv)} items: product posts and items the engine scored under {MIN_SCORE}, or did not read)", "", "Listed in `" + str(OUT) + "`; in neither pool."]
    L += ["", "## How to read it, and what it cannot say", "", "- A day's move belongs to everything that happened that day. Where 'other items that session' is not 0, the same move stands in several rows and is counted once in the totals; it cannot be split from daily prices.",
          "- For news about the whole AI group the chip fund falls too, so 'stock minus chip fund' is near zero by construction; read 'stock alone' for those.", "- The totals add market moves on news days; they are not a valuation and they leave out every day with no recorded item.",
          "- Press stories are entered by hand in `data_provenance/pool/manual_items.csv`, with how well their time is known.", "- Sources: the listener's log; Yahoo daily prices (adjusted closes); the hand list. Third-party press: claims unverified."]
    DOCS.mkdir(exist_ok=True); (DOCS / f"pool_{TICKER}.md").write_text("\n".join(L) + "\n")
    print(f"{NAME} pool: {len(rows)} items in the log ({new} new now, {filled} effects filled in now, {len(pend)} waiting for their first close); highest close {high:,.2f} on {high_day:%Y-%m-%d}; last close {last:,.2f} ({(last / high - 1) * 100:+.1f}%).")
    print(f"  SUBTRACTION since the high: {len(sub)} items, {tot(sub):+.1f}% against the chip fund | added back since the high: {len(add)} items, {tot(add):+.1f}% | up to the high: {len(before)} items | not valued: {len(nv)}")
    for r in (sub + add)[-12:]: print(f"    {r['released_ny']} | {r['side']:<11} | 1 session {r['rel_1'] or 'waiting':>7} vs chip fund, {r['raw_1'] or 'waiting':>7} alone | shared with {r['shared_with'] or '0'} | {r['title'][:80]}")
    print(f"-> docs/pool_{TICKER}.md, {OUT}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("cmd", choices=["run"]); ap.parse_args(); cmd_run()
