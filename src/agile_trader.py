"""agile_trader.py -- THE AGILE TRADER: a test that trades the way the founder described on 2 Jan 2027, not the way a fixed machine does.
THE SLOPE, in his words: when fundamental news about a company is published, its price moves the way of the news from that moment and keeps going for the rest
of the session, as long as no other fundamental news comes in; a turning point in the price (a V) means other news has come, and the move after the turn is the next slope.
THE LOGICS (eight; each is a way of deciding, not a fixed number):
  1. IN ON THE NEWS: in within moments of the first sight of a fundamental story, in the direction it is read (the teacher's reading of the headline).
  2. NEWS OUTSIDE THE SESSION: in at the open (or before the open, or not at all: the search tries each).
  3. STAY IN for the rest of the session while nothing turns.
  4. OUT ON OPPOSITE NEWS: a fundamental story read the other way ends the trade and starts one the other way.
  5. OUT AT THE TURNING POINT: the price has come back from its best level since the entry by more than k times the share's own usual 15-minute move.
  6. GO WITH THE TURN: after a turning point, in the other way (the next slope), at most three times a day.
  7. OUT AT THE CLOSE: nothing is held overnight.
  8. COST: the founder's fee board, for the number of shares traded.
What it prints: the money first (per trade and on US$200,000 a trade), then what happens when the few settings are changed (found on every other session, then shown on
the sessions not used), then what news was on file near each turning point. No pass or fail: it says which way of trading made money and which part loses it.
SECOND VERSION, 2 Jan 2027 evening. The first run showed my turning point was far too sensitive: it looked at every minute and called a turn as soon as the price came
back by two usual 15-minute moves, so trades lasted a middle 13 minutes and the engine changed sides on ordinary wiggles (IBM, 8 Dec: four trades in the first hour of a day
that rose all day). A TURNING POINT NOW: looked at every 5 minutes, not before the trade is 15 minutes old; the price must have come back from its best level by at least
k usual 15-minute moves AND by at least a third of what the trade had gained at its best. Going with the turn: once a day. A setting with a stop when the price goes against
the reading is tried too. COST: the founder's fee board exactly (so much a share and an order: about US$4 to buy and US$8 to sell 740 shares of a US$270 share), nothing added.
THIRD VERSION, 2 Jan 2027 night (TRACK 3.187). The founder: the parts are meant to be CONNECTED. The price alone does not decide a turning point: it only raises the question.
A come-back of the price counts as a turning point only when a fundamental story about the company, one that does not agree with the trade, was first seen after the trade
went in and within the 45 minutes before the come-back (the news answers the question; the story the trade went in on cannot also be the reason for leaving it);
with no such story the first news still rules the session and the trade stays in. Each such minute is written to data_provenance/press_index/agile_holes.jsonl: the questions
for the search layer (Gemini finds what was published, Claude reads it). A story whose first publisher is one that the teacher read as 'not fundamental' in 80% or more of its
stories (20 or more) is treated as opinion: it cannot open, end or turn a trade.
    python -m src.agile_trader run        # free: the result, docs/agile_trader.md, and a page of real cases with every trade drawn (processed/agile_cases.html)
"""
from __future__ import annotations
import argparse, html, json, random
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
import pandas as pd
from src import news_backtest as B

DOC = Path("docs/agile_trader.md"); PAGE = Path("processed/agile_cases.html"); RUNS = Path("data_provenance/press_index/agile_runs.jsonl")
SIZE = 200_000; MAXFLIP = 1; NY = B.NY      # the amount of a trade; the cost is the founder's fee board for that many shares (src/real_cost.py), nothing added
ASKED = dict(delay=1, k=4.0, frac=0.33, bar=5, hold=15, stop=0.0, follow=True, night="open", news=45)      # THIRD VERSION: a come-back is a turning point only with fundamental news first seen in the 45 minutes before
SECOND = dict(delay=1, k=4.0, frac=0.33, bar=5, hold=15, stop=0.0, follow=True, night="open", news=0)      # the second version: the price alone decides (kept for comparison)
FIRST = dict(delay=1, k=2.0, frac=0.0, bar=1, hold=0, stop=0.0, follow=True, night="open", news=0)      # the first version's turning point (too sensitive), kept for comparison
GRID = ([dict(delay=1, k=k, frac=fr, bar=5, hold=h, stop=sp, follow=f, night=n, news=nw) for k in (2.0, 4.0, 6.0) for fr in (0.0, 0.33, 0.5) for h in (0, 15, 30) for sp in (0.0, 4.0) for f in (True, False) for n in ("open", "skip") for nw in (0, 45, 90)]
        + [dict(delay=1, k=0.0, frac=0.0, bar=5, hold=0, stop=sp, follow=False, night=n, news=0) for sp in (0.0, 4.0) for n in ("open", "pre", "skip")] + [FIRST])
SOFT_SHARE = 0.8; SOFT_MIN = 20; HOLESF = Path("data_provenance/press_index/agile_holes.jsonl"); _HOLES = None; _SOFT = {}      # a publisher is "soft" when the teacher read that share of its stories as not fundamental
_DAY = {}; _U = {}


def _usual(tk: str) -> dict:
    """the share's own usual 15-minute move, for each session: the middle of its 15-minute moves (without sign, in %) over the five sessions before"""
    if tk not in _U:
        s = B.bars(tk); out = {}; per = {}
        for d in B.tdays(tk):
            x = s[pd.Timestamp(f"{d} 09:30", tz=NY): pd.Timestamp(f"{d} 00:00", tz=NY) + pd.Timedelta(minutes=B.close_min(d) - 1)].iloc[::15]; per[d] = (x.pct_change().abs().dropna() * 100).tolist()
        days = sorted(per); allv = [v for d in days for v in per[d]] or [0.2]
        for i, d in enumerate(days):
            v = [x for dd in days[max(0, i - 5): i] for x in per[dd]]; out[d] = float(np.median(v if len(v) >= 20 else allv))
        _U[tk] = out
    return _U[tk]


def _minutes(tk: str, day: str, pre: bool):
    """the share's prices minute by minute for one day (from 04:00 when pre, else from 09:30) to the session's last minute; gaps carry the last price"""
    key = (tk, day, pre)
    if key not in _DAY:
        t0 = pd.Timestamp(f"{day} {'04:00' if pre else '09:30'}", tz=NY); t1 = pd.Timestamp(f"{day} 00:00", tz=NY) + pd.Timedelta(minutes=B.close_min(day) - 1); s = B.bars(tk)[t0:t1]
        _DAY[key] = (t0, s.reindex(pd.date_range(t0, t1, freq="1min")).ffill().bfill().values.tolist()) if len(s) >= 100 else (t0, None)
    return _DAY[key]


def simulate(tk: str, day: str, ev: list, st: dict, U: float, seen: list = None) -> list:
    """one share, one session. ev: (time of first sight, +1 or -1, headline, kind). seen: every story about the company that day (time, kind, ...), for the question asked at a come-back. Returns the trades"""
    pre = st["night"] == "pre"; t0, px = _minutes(tk, day, pre)
    if px is None: return []
    n = len(px); op = pd.Timestamp(f"{day} 09:30", tz=NY); at = {}
    sm = [(int(np.ceil((x[0] - t0).total_seconds() / 60.0)), x[1], x[2]) for x in (seen or []) if x[1] in B.FUND]      # the minute by which each fundamental story about the company was seen, its kind, its direction
    for t, d, head, kind in ev:
        if t < op and st["night"] == "skip": continue
        i = max(0, int(np.ceil((t - t0).total_seconds() / 60.0)) + st["delay"]) if t >= t0 else 0
        if i < n - 5: at.setdefault(i, []).append((d, head, kind, t))
    from src import real_cost as RC
    T = []; pos = 0; flips = 0; cur = None; tm = lambda i: t0 + pd.Timedelta(minutes=i)
    def close(i, why, calc=""):
        nonlocal pos, cur
        fee, amt = RC.round_trip(cur["p_in"], float(px[i]), SIZE, short=(pos < 0)); gross = pos * (px[i] / cur["p_in"] - 1.0) * 100.0; cost = fee / amt * 100.0 if amt else 0.0
        cur.update(t_out=tm(i), p_out=float(px[i]), why_out=why, gross=gross, cost=cost, fee=fee, pnl=gross - cost, calc=calc); T.append(cur); pos = 0; cur = None
    def open_(i, d, why, head="", kind=""):
        nonlocal pos, cur
        pos = d; cur = dict(tk=tk, day=day, side=d, i_in=i, t_in=tm(i), p_in=float(px[i]), why_in=why, head=head, kind=kind, best=float(px[i]), i_best=i)
    for i in range(n):
        p = px[i]
        if i in at:
            d = int(np.sign(sum(x[0] for x in at[i]))); h = at[i][0]
            if d and pos != d:
                if pos: close(i, "news the other way")
                open_(i, d, "news", h[1], h[2])
        if pos and i < n - 1:
            if (pos > 0 and p > cur["best"]) or (pos < 0 and p < cur["best"]): cur["best"] = p; cur["i_best"] = i
            age = i - cur["i_in"]; lost = -pos * (p / cur["p_in"] - 1.0)
            if st["stop"] and lost >= st["stop"] * U / 100.0: close(i, "the price went against the reading", f"{lost * 100:.2f}% against the entry; the limit was {st['stop'] * U:.2f}% ({st['stop']:g} times the usual 15-minute move of {U:.2f}%)")
            elif (st["k"] or st["frac"]) and age >= st["hold"] and age % st["bar"] == 0:
                gain = pos * (cur["best"] - cur["p_in"]) / cur["p_in"]; back = pos * (cur["best"] - p) / cur["best"]; need = max(st["k"] * U / 100.0, st["frac"] * gain)
                if back >= need > 0:
                    nb = st.get("news", 0); found = [x for x in sm if max(i - nb, cur["i_in"]) < x[0] <= i and x[2] != ("up" if pos > 0 else "down")] if nb else []
                    if nb and not found:
                        if cur.get("hole_at") != cur["i_best"]:
                            cur["hole_at"] = cur["i_best"]; cur.setdefault("stayed", []).append(f"{tm(i):%H:%M}: the price had come back {back * 100:.2f}% from its best level {cur['best']:.2f} (the limit was {need * 100:.2f}%), but no fundamental story about the company that speaks against the trade was first seen since the trade went in and within the {nb} minutes before. Not counted as a turning point: stayed in")
                            if _HOLES is not None: _HOLES.append(dict(tk=tk, day=day, at=f"{tm(i):%H:%M}", side=pos, best=round(cur["best"], 2), best_at=f"{tm(cur['i_best']):%H:%M}", back=round(back * 100, 3), limit=round(need * 100, 3), gain=round(gain * 100, 3), i=i))
                    else:
                        side = pos; close(i, "turning point", f"best level {cur['best']:.2f} at {tm(cur['i_best']):%H:%M} ({gain * 100:+.2f}% from the entry); the price came back {back * 100:.2f}% from it; the limit was {need * 100:.2f}% (the larger of {st['k']:g} times the usual 15-minute move of {U:.2f}% and {st['frac']:.0%} of the gain)" + (f"; fundamental news about the company was first seen in the {nb} minutes before, at {tm(found[-1][0]):%H:%M} [{found[-1][1]}]" if found else ""))
                        if st["follow"] and flips < MAXFLIP and i < n - 30: flips += 1; open_(i, -side, "after the turn")
        if i == n - 1 and pos: close(i, "the close")
    return T


def _events(H: list, RT: dict) -> tuple:
    """for each share-day: the fundamental stories with a direction (first sight, direction, headline, kind), and every story of any kind (for the turning points).
    A story whose FIRST publisher is a soft one (the teacher read SOFT_SHARE or more of that publisher's stories as not fundamental) is treated as opinion"""
    F = {}; A = {}; cnt = {}
    for h in H:
        r = RT.get((h["tk"], h["head"][:150])); pub = (h.get("domains") or [""])[0]
        if r is not None and pub: c = cnt.setdefault(pub, [0, 0]); c[0] += 1; c[1] += r.get("kind") not in B.FUND
    _SOFT.clear(); _SOFT.update({d: (n, o / n) for d, (n, o) in cnt.items() if n >= SOFT_MIN and o / n >= SOFT_SHARE})
    for h in H:
        r = RT.get((h["tk"], h["head"][:150])); t = pd.Timestamp(h["t1"]).tz_convert(NY) if h.get("t1") else None
        if r is None or t is None: continue
        soft = (h.get("domains") or [""])[0] in _SOFT; kind = "OPN" if soft and r.get("kind") in B.FUND else r.get("kind", "")
        A.setdefault((h["tk"], h["day"]), []).append((t, kind, r.get("dir", "none"), h["head"]))
        if not soft and r.get("about") and r.get("cls") == "business" and not r.get("recap") and r.get("dir") in ("up", "down"): F.setdefault((h["tk"], h["day"]), []).append((t, 1 if r["dir"] == "up" else -1, h["head"], r.get("kind", "")))
    return F, A


def _sum(T: list) -> dict:
    if not T: return dict(n=0, won=float("nan"), avg=float("nan"), tot=0.0, usd=0.0)
    p = np.array([t["pnl"] for t in T]); return dict(n=len(T), won=float(100.0 * (p > 0).mean()), avg=float(p.mean()), tot=float(p.sum()), usd=float(p.sum() / 100.0 * SIZE))


def cmd_run():
    global _HOLES
    from src import gemini_watch as W
    H, _R2 = B._press_load(); K = [r for r in B._jl(B.KOUT) if r.get("p") == B.KPROMPT]
    if not H or not K: raise SystemExit("The stories or the teacher's reading are not on file.")
    print("Listing the sessions with stored minute prices (free; Yahoo) ...", flush=True); cov = sorted({(tk, d) for tk in W.POOL for d, _a, _b in B._windows(tk) if d <= B.PRESS_LAST} & {(r.get("tk"), r.get("day")) for r in B._jl(B.PDONE)})
    RT = B._kind_R(H, K); F, A = _events(H, RT); days = sorted({d for _t, d in cov}); odd = set(days[0::2]); L = []
    def P(x=""): print(x, flush=True); L.append(x)
    def run(st):
        T = []
        for tk, d in cov:
            if (tk, d) in F: T += simulate(tk, d, F[(tk, d)], st, _usual(tk).get(d, 0.2), A.get((tk, d), []))
        return T
    row = lambda nm, s: f"| {nm} | {s['n']} | {s['won']:.0f}% | {s['avg']:+.3f}% | {s['tot']:+.1f}% | {s['usd']:+,.0f} |" if s["n"] else f"| {nm} | 0 | | | | |"
    def name(st):
        if st == FIRST: return "THE FIRST VERSION (turn = back by 2 usual moves, looked at every minute, up to 3 changes of side)"
        if st == SECOND: return "THE SECOND VERSION (turn = back by 4 usual moves and 33% of the gain, not in the first 15 min; the price alone decides; then go with the turn)"
        turn = "hold to the close (no exit at a turn)" if not (st["k"] or st["frac"]) else "turn = back by " + f"{st['k']:g} usual moves" + (f" and {st['frac']:.0%} of the gain" if st["frac"] else "") + (f", not in the first {st['hold']} min" if st["hold"] else "") + (f", only with fundamental news first seen in the {st['news']} min before" if st.get("news") else "") + ("; then go with the turn" if st["follow"] else "")
        return turn + (f"; stop at {st['stop']:g} usual moves against" if st["stop"] else "") + "; news of the night: " + {"open": "at the open", "pre": "before the open (04:00)", "skip": "not traded"}[st["night"]]
    print("   trading the way he described ...", flush=True); _HOLES = []; T = run(ASKED); holes = _HOLES; _HOLES = None; nd = sum(1 for k in cov if k in F); by_first = {}
    for t in T:
        if t["why_in"] == "news": by_first.setdefault((t["tk"], t["day"]), t["kind"])
    P(f"THE AGILE TRADER, {datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC. {len(cov)} share-days (sessions {days[0]} to {days[-1]}); on {nd} of them the index saw a fundamental story with a direction for that company. Cost taken off every trade: the founder's fee board for the number of shares that US${SIZE:,} buys (average here US${np.mean([t['fee'] for t in T]) if T else 0:.2f} a trade, in and out together). All results are the share's own price: no comparison with other shares is taken off.")
    P("Publishers treated as opinion (the teacher read 80% or more of their stories as not fundamental; counted on this same month, in live use on the past): " + (", ".join(f"{d} ({v[1]:.0%} of {v[0]})" for d, v in sorted(_SOFT.items(), key=lambda kv: -kv[1][0])) or "none") + ".")
    P(""); P(f"1. THE WAY THE FOUNDER DESCRIBED IT ({name(ASKED)})"); P(f"| trades | number | made money | average a trade, after cost | all trades added | on US${SIZE:,} a trade, US$ |"); P("|---|---|---|---|---|---|")
    P(row("ALL", _sum(T))); P(row("in on the news", _sum([t for t in T if t["why_in"] == "news"]))); P(row("in after a turning point (the next slope)", _sum([t for t in T if t["why_in"] == "after the turn"])))
    P(row("long", _sum([t for t in T if t["side"] > 0]))); P(row("short", _sum([t for t in T if t["side"] < 0])))
    P(row("news first seen before the open", _sum([t for t in T if t["why_in"] == "news" and t["t_in"].hour * 60 + t["t_in"].minute <= 571]))); P(row("news first seen inside the session", _sum([t for t in T if t["why_in"] == "news" and t["t_in"].hour * 60 + t["t_in"].minute > 571])))
    for why in ("the close", "turning point", "news the other way"): P(row(f"ended by: {why}", _sum([t for t in T if t["why_out"] == why])))
    for why in ("the price went against the reading",):
        if any(t["why_out"] == why for t in T): P(row(f"ended by: {why}", _sum([t for t in T if t["why_out"] == why])))
    P(row("without the news on law and regulation (days whose first news was of another kind)", _sum([t for t in T if by_first.get((t["tk"], t["day"])) != "LAW"])))
    opp = [dict(t, pnl=-t["gross"] - t["cost"]) for t in T]; P(row("for comparison: every one of these trades taken the OTHER way", _sum(opp)))
    P(""); P("By the kind of the news (trades that went in on the news):"); P(f"| kind | number | made money | average a trade | all added | on US${SIZE:,} a trade, US$ |"); P("|---|---|---|---|---|---|")
    for k, nm in B.FUND.items():
        s = _sum([t for t in T if t["why_in"] == "news" and t["kind"] == k])
        if s["n"]: P(row(f"{k}: {nm}", s))
    # ---- 2. the settings changed: found on every other session, shown on the sessions not used
    print(f"   trying {len(GRID)} ways of setting the same logics (about two to three minutes) ...", flush=True); res = []
    for st in GRID:
        X = run(st); a = _sum([t for t in X if t["day"] in odd]); b = _sum([t for t in X if t["day"] not in odd]); res.append((st, a, b))
    good = sorted([r for r in res if r[1]["n"] >= 30 and r[0] != FIRST], key=lambda r: -r[1]["avg"]); both = [r for r in good if r[1]["avg"] > 0 and r[2]["avg"] > 0]; asked = next(r for r in res if r[0] == ASKED); first_v = next(r for r in res if r[0] == FIRST); second = next(r for r in res if r[0] == SECOND); holdc = next(r for r in res if not (r[0]["k"] or r[0]["frac"]) and not r[0]["stop"] and r[0]["night"] == "open")
    P(""); P(f"2. THE SAME LOGICS WITH OTHER SETTINGS. {len(GRID) - 1} ways were tried. Each was judged on every other session ({len(odd)} sessions, 'found on') and then shown on the sessions not used ({len(days) - len(odd)}, 'shown on'). A way that is good on both is worth more than one that is good on the first only.")
    P("| way of trading | found on: trades | average a trade | shown on: trades | average a trade | all added, both |"); P("|---|---|---|---|---|---|")
    for st, a, b in good[:8] + [asked, second, holdc, first_v]: P(f"| {name(st)}{' (THE WAY DRAWN ON THE PAGE)' if st == ASKED else ''} | {a['n']} | {a['avg']:+.3f}% | {b['n']} | {b['avg']:+.3f}% | {a['tot'] + b['tot']:+.1f}% = US${(a['tot'] + b['tot']) / 100 * SIZE:+,.0f} |")
    P(f"Ways that made money on BOTH halves: {len(both)} of {len(good)}." + (f" The best of them on the first half: {name(both[0][0])}." if both else " None did; see 4 for the part that loses the money."))
    res = [r for r in res if r[0] != FIRST]
    for lab, key in (("size of the come-back that counts as a turn, in usual moves (0 = hold to the close)", "k"), ("share of the gain given back", "frac"), ("minutes before a turn can count", "hold"), ("going with the turn", "follow"), ("stop when the price goes against the reading, in usual moves (0 = none)", "stop"), ("news of the night", "night"), ("minutes looked back for fundamental news before a come-back counts as a turn (0 = the price alone decides)", "news")):
        vals = sorted({r[0][key] for r in res}, key=lambda v: (isinstance(v, str), v)); P(f"   Average a trade over all sessions, by {lab}: " + "; ".join(f"{v}: {np.mean([(r[1]['tot'] + r[2]['tot']) / max(r[1]['n'] + r[2]['n'], 1) for r in res if r[0][key] == v]):+.3f}%" for v in vals) + ".")
    # ---- 3. the turning points: what news was on file near them
    px = B.pool_px(); turns = [t for t in T if t["why_out"] == "turning point"]; c = Counter(); near = {}
    for t in turns:
        w0 = t["t_out"] - pd.Timedelta(minutes=45); w1 = t["t_out"] + pd.Timedelta(minutes=10); S = [x for x in A.get((t["tk"], t["day"]), []) if w0 <= x[0] <= w1]; near[id(t)] = S; pool = float("nan")
        try:
            o = px.drop(columns=[t["tk"]]).loc[t["t_out"]: t["t_out"] + pd.Timedelta(minutes=30)]; pool = float((o.iloc[-1] / o.iloc[0] - 1.0).mean() * 100.0) if len(o) > 5 else float("nan")
        except Exception: pass
        t["pool_after"] = pool; fund = any(x[1] in B.FUND for x in S)
        c["a fundamental story about the company"] += fund; c["only opinion, recap or noise about the company"] += bool(S) and not fund; c["no story about the company on file"] += not S; c["the other pool shares moved the same way in the next 30 minutes (0.2% or more)"] += pool == pool and -t["side"] * pool >= 0.2
    P(""); P(f"3. THE TURNING POINTS. {len(turns)} trades ended at a turning point. In the 45 minutes before and 10 after each, the record of the press held: " + "; ".join(f"{k}: {v}" for k, v in c.items()) + ". The record holds headlines that name the company; a post by a politician or a market-wide headline that does not name it is not in it yet.")
    hs = []
    for h in holes:
        _t0, pxx = _minutes(h["tk"], h["day"], ASKED["night"] == "pre")
        if pxx: hs.append(h["side"] * (pxx[-1] / pxx[h["i"]] - 1.0) * 100.0)
    HOLESF.parent.mkdir(parents=True, exist_ok=True); HOLESF.write_text("".join(json.dumps({k: v for k, v in h.items() if k != "i"}) + "\n" for h in holes), encoding="utf-8")
    P(f"   NOT COUNTED AS A TURN: {len(holes)} times the price came back by the limit while no fundamental story against the trade had been first seen since the trade went in and within the {ASKED['news']} minutes before; the trade stayed in." + (f" From that minute to the close the share went {np.mean(hs):+.3f}% further in the trade's own direction on average (it went on in that direction on {100.0 * np.mean([x > 0 for x in hs]):.0f}% of them)." if hs else "") + f" These minutes are the questions for the search layer: {HOLESF}.")
    # ---- 4. where the money is made and lost
    first = [t for t in T if t["why_in"] == "news"]; hold = [(t["t_out"] - t["t_in"]).total_seconds() / 60 for t in first]
    P(""); P("4. WHERE IT IS MADE AND LOST (the way he described it).")
    if first:
        w = [t for t in first if t["pnl"] > 0]; l = [t for t in first if t["pnl"] <= 0]
        P(f"   Trades in on the news: {len(first)}; held a middle {np.median(hold):.0f} minutes. Winners: {len(w)}, average {np.mean([t['pnl'] for t in w]) if w else 0:+.2f}%. Losers: {len(l)}, average {np.mean([t['pnl'] for t in l]) if l else 0:+.2f}%.")
        P(f"   The price went the way of the reading in the first 5 minutes after going in on {100.0 * np.mean([1 if (t['side'] * (_minutes(t['tk'], t['day'], False)[1][min(int((t['t_in'] - pd.Timestamp(t['day'] + ' 09:30', tz=NY)).total_seconds() // 60) + 5, len(_minutes(t['tk'], t['day'], False)[1]) - 1)] / t['p_in'] - 1)) > 0 else 0 for t in first if t['t_in'] >= pd.Timestamp(t['day'] + ' 09:30', tz=NY)]):.0f}% of them.")
    res = res + [first_v]; json_ok = lambda s: {k: (None if isinstance(v, float) and v != v else v) for k, v in s.items()}
    DOC.parent.mkdir(exist_ok=True); DOC.write_text("# The agile trader: the founder's way of trading the news, on the record of the press\n\nDefined in TRACK 3.184. No headline is printed here; the page of real cases stays on his computer.\n\n" + "\n".join(("\n" if x.startswith("| ") and i and not L[i - 1].startswith("|") else "") + x for i, x in enumerate(L)) + "\n", encoding="utf-8")
    RUNS.parent.mkdir(parents=True, exist_ok=True)
    with RUNS.open("a", encoding="utf-8") as f: f.write(json.dumps(dict(at=datetime.now(timezone.utc).isoformat(timespec="seconds"), share_days=len(cov), asked=json_ok(_sum(T)), grid=[dict(st=st, found=json_ok(a), shown=json_ok(b)) for st, a, b in res], both=len(both), best=both[0][0] if both else None)) + "\n")
    _page(T, F, A, near, both[0][0] if both else None, run)
    print(f"-> {DOC}, {RUNS} (one line a run, kept), {PAGE} (the real cases; on this computer only). Open it with:  open {PAGE}")


def _page(T: list, F: dict, A: dict, near: dict, best, run):
    esc = html.escape; mod = lambda t: t.hour * 60 + t.minute; rnd = random.Random(B.SEED); by = {}
    for t in T: by.setdefault((t["tk"], t["day"]), []).append(t)
    def card(key, title=""):
        tk, day = key; t0, px = _minutes(tk, day, False); TT = by.get(key, [])
        if px is None: return ""
        ser = [(tk, "#c0392b", [(570 + i, (p / px[0] - 1.0) * 100.0) for i, p in enumerate(px)])]; marks = []; lines = []
        for t, d, head, kind in sorted(F.get(key, []), key=lambda x: x[0]):
            same = t.strftime("%Y-%m-%d") == day and mod(t) >= 570; marks.append((mod(t) if same else 570, "news", "#2980b9")); lines.append(f"&bull; News, first seen {t:%d %b %H:%M} New York, kind {kind}, read as {'UP' if d > 0 else 'DOWN'}: {esc(head)}")
        for t in TT:
            marks.append((mod(t["t_in"]), "in " + ("long" if t["side"] > 0 else "short"), "#27ae60")); marks.append((mod(t["t_out"]), "out", "#8e44ad")); nn = near.get(id(t), [])
            lines.append(f"&rarr; <b>{'LONG' if t['side'] > 0 else 'SHORT'}</b> in at {t['t_in']:%H:%M} ({t['why_in']}) at {t['p_in']:.2f}; out at {t['t_out']:%H:%M} ({t['why_out']}) at {t['p_out']:.2f}: <b>{t['pnl']:+.2f}%</b> after cost = US${t['pnl'] / 100 * SIZE:+,.0f} on US${SIZE:,} (fees US${t['fee']:.2f})." + (f" <i>How it was decided: {esc(t['calc'])}.</i>" if t.get("calc") else "")
                         + ((" News on file near this turning point: " + "; ".join(f"{x[0]:%H:%M} [{x[1]}] {esc(x[3][:90])}" for x in nn[:4]) if nn else " No story about the company on file near this turning point.") + (f" The other pool shares moved {t['pool_after']:+.2f}% in the next 30 minutes." if t.get("pool_after") == t.get("pool_after") else "") if t["why_out"] == "turning point" else ""))
            lines += [f"&nbsp;&nbsp;&nbsp;<i>{esc(x)}.</i>" for x in t.get("stayed", [])]
        tot = sum(t["pnl"] for t in TT); return f'<div class="card"><b>{esc(tk)}, {day}{title}</b> &mdash; {len(TT)} trades, together {tot:+.2f}% (US${tot / 100 * SIZE:+,.0f})<br>' + "<br>".join(lines) + f'<br>{B._svg(ser, marks, 570, B.close_min(day))}</div>'
    keys = sorted(by); named = [k for k in (("NVDA", "2026-12-16"), ("IBM", "2026-12-08"), ("MU", "2026-12-18")) if k in by or k in F]; tot = {k: sum(t["pnl"] for t in by[k]) for k in keys}; bestk = sorted(keys, key=lambda k: -tot[k])[:6]; worst = sorted(keys, key=lambda k: tot[k])[:6]; rest = [k for k in keys if k not in named + bestk + worst]; rnd.shuffle(rest)
    out = ['<html><head><meta charset="utf-8"><title>The agile trader on real cases</title><style>body{font-family:-apple-system,Helvetica,Arial,sans-serif;max-width:900px;margin:24px auto;line-height:1.45;color:#222}.card{border:1px solid #ccc;border-radius:10px;padding:12px 14px;margin:14px 0;background:#fafafa}.def{background:#eef6ff;border-radius:10px;padding:10px 14px}</style></head><body>',
           f'<h1>The agile trader on real cases</h1><p>Made {datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC. The red line is the share&#39;s own price in % since 09:30 New York. Blue = the index first saw a fundamental story. Green = a trade goes in. Purple = it comes out. This page stays on this computer.</p>',
           '<div class="def"><b>The way of trading drawn here (the founder&#39;s, 2 Jan 2027):</b> in one minute after the first sight of fundamental news, in the direction it is read; news of the night is traded at the open; stay in for the rest of the session; out when fundamental news the other way comes, or at a turning point. A turning point: looked at every 5 minutes, not in the first 15 minutes of a trade; the price has come back from its best level by at least 4 of the share&#39;s usual 15-minute moves AND by at least a third of what the trade had gained at its best. After a turning point, in the other way, once a day; out at the close; cost by the founder&#39;s fee board. THIRD VERSION: the come-back counts as a turning point only when a fundamental story about the company that does not agree with the trade was first seen after the trade went in and within the 45 minutes before; with no such story the trade stays in, and the page says so under the trade. Under every exit the page says how it was decided.</div>',
           "<h2>The cases the founder named</h2>" + "".join(card(k) for k in named), "<h2>The 6 days that made the most</h2>" + "".join(card(k) for k in bestk), "<h2>The 6 days that lost the most</h2>" + "".join(card(k) for k in worst), f"<h2>{min(10, len(rest))} days drawn by lot</h2>" + "".join(card(k) for k in rest[:10]), "</body></html>"]
    PAGE.parent.mkdir(exist_ok=True); PAGE.write_text("\n".join(out), encoding="utf-8")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("cmd", choices=["run"]); a = ap.parse_args(); cmd_run()
