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
  8. COST: the founder's own figure, at most US$50 a trade of US$200,000 (2.5 bp a round trip).
What it prints: the money first (per trade and on US$200,000 a trade), then what happens when the few settings are changed (found on every other session, then shown on
the sessions not used), then what news was on file near each turning point. No pass or fail: it says which way of trading made money and which part loses it.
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
COST = 0.025; SIZE = 200_000; MAXFLIP = 3; NY = B.NY      # cost in % of the amount a round trip: US$50 on US$200,000 (the founder, 2 Jan 2027)
ASKED = dict(delay=1, k=2.0, follow=True, night="open")      # the way he described it: in at once, out at the turn, go with the turn, news of the night traded at the open
GRID = [dict(delay=d, k=k, follow=f, night=n) for d in (1, 5, 10) for k in (1.0, 1.5, 2.0, 3.0, 0.0) for f in (True, False) for n in ("open", "pre", "skip") if not (k == 0.0 and f)]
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


def simulate(tk: str, day: str, ev: list, st: dict, U: float) -> list:
    """one share, one session. ev: (time of first sight, +1 or -1, headline, kind). Returns the trades"""
    pre = st["night"] == "pre"; t0, px = _minutes(tk, day, pre)
    if px is None: return []
    n = len(px); op = pd.Timestamp(f"{day} 09:30", tz=NY); at = {}
    for t, d, head, kind in ev:
        if t < op and st["night"] == "skip": continue
        i = max(0, int(np.ceil((t - t0).total_seconds() / 60.0)) + st["delay"]) if t >= t0 else 0
        if i < n - 5: at.setdefault(i, []).append((d, head, kind, t))
    T = []; pos = 0; flips = 0; cur = None; lim = st["k"] * U / 100.0
    def close(i, why):
        nonlocal pos, cur
        cur.update(t_out=t0 + pd.Timedelta(minutes=i), p_out=float(px[i]), why_out=why, pnl=pos * (px[i] / cur["p_in"] - 1.0) * 100.0 - COST); T.append(cur); pos = 0; cur = None
    def open_(i, d, why, head="", kind=""):
        nonlocal pos, cur
        pos = d; cur = dict(tk=tk, day=day, side=d, t_in=t0 + pd.Timedelta(minutes=i), p_in=float(px[i]), why_in=why, head=head, kind=kind, best=float(px[i]))
    for i in range(n):
        p = px[i]
        if i in at:
            d = int(np.sign(sum(x[0] for x in at[i]))); h = at[i][0]
            if d and pos != d:
                if pos: close(i, "news the other way")
                open_(i, d, "news", h[1], h[2])
        if pos:
            cur["best"] = max(cur["best"], p) if pos > 0 else min(cur["best"], p)
            if lim and pos * (cur["best"] - p) / cur["best"] >= lim and i < n - 1:
                side = pos; close(i, "turning point")
                if st["follow"] and flips < MAXFLIP and i < n - 15: flips += 1; open_(i, -side, "after the turn")
        if i == n - 1 and pos: close(i, "the close")
    return T


def _events(H: list, RT: dict) -> tuple:
    """for each share-day: the fundamental stories with a direction (first sight, direction, headline, kind), and every story of any kind (for the turning points)"""
    F = {}; A = {}
    for h in H:
        r = RT.get((h["tk"], h["head"][:150])); t = pd.Timestamp(h["t1"]).tz_convert(NY) if h.get("t1") else None
        if r is None or t is None: continue
        A.setdefault((h["tk"], h["day"]), []).append((t, r.get("kind", ""), r.get("dir", "none"), h["head"]))
        if r.get("about") and r.get("cls") == "business" and not r.get("recap") and r.get("dir") in ("up", "down"): F.setdefault((h["tk"], h["day"]), []).append((t, 1 if r["dir"] == "up" else -1, h["head"], r.get("kind", "")))
    return F, A


def _sum(T: list) -> dict:
    if not T: return dict(n=0, won=float("nan"), avg=float("nan"), tot=0.0, usd=0.0)
    p = np.array([t["pnl"] for t in T]); return dict(n=len(T), won=float(100.0 * (p > 0).mean()), avg=float(p.mean()), tot=float(p.sum()), usd=float(p.sum() / 100.0 * SIZE))


def cmd_run():
    from src import gemini_watch as W
    H, _R2 = B._press_load(); K = [r for r in B._jl(B.KOUT) if r.get("p") == B.KPROMPT]
    if not H or not K: raise SystemExit("The stories or the teacher's reading are not on file.")
    print("Listing the sessions with stored minute prices (free; Yahoo) ...", flush=True); cov = sorted({(tk, d) for tk in W.POOL for d, _a, _b in B._windows(tk) if d <= B.PRESS_LAST} & {(r.get("tk"), r.get("day")) for r in B._jl(B.PDONE)})
    RT = B._kind_R(H, K); F, A = _events(H, RT); days = sorted({d for _t, d in cov}); odd = set(days[0::2]); L = []
    def P(x=""): print(x, flush=True); L.append(x)
    def run(st, which=None):
        T = []
        for tk, d in cov:
            if (tk, d) in F and (which is None or (d in odd) == which): T += simulate(tk, d, F[(tk, d)], st, _usual(tk).get(d, 0.2))
        return T
    row = lambda nm, s: f"| {nm} | {s['n']} | {s['won']:.0f}% | {s['avg']:+.3f}% | {s['tot']:+.1f}% | {s['usd']:+,.0f} |" if s["n"] else f"| {nm} | 0 | | | | |"
    name = lambda st: f"in {st['delay']} min after the first sight; " + ("no exit at a turn" if not st["k"] else f"out when the price comes back by {st['k']:g} times its usual 15-minute move" + ("; then go with the turn" if st["follow"] else "")) + "; news of the night: " + {"open": "in at the open", "pre": "in before the open (from 04:00)", "skip": "not traded"}[st["night"]]
    print("   trading the way he described ...", flush=True); T = run(ASKED); nd = sum(1 for k in cov if k in F)
    P(f"THE AGILE TRADER, {datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC. {len(cov)} share-days (sessions {days[0]} to {days[-1]}); on {nd} of them the index saw a fundamental story with a direction for that company. Cost taken off every trade: {COST * 100:.1f} bp (US$50 on US${SIZE:,}, the founder's figure). All results are the share's own price: no comparison with other shares is taken off.")
    P(""); P(f"1. THE WAY THE FOUNDER DESCRIBED IT ({name(ASKED)})"); P(f"| trades | number | made money | average a trade, after cost | all trades added | on US${SIZE:,} a trade, US$ |"); P("|---|---|---|---|---|---|")
    P(row("ALL", _sum(T))); P(row("in on the news", _sum([t for t in T if t["why_in"] == "news"]))); P(row("in after a turning point (the next slope)", _sum([t for t in T if t["why_in"] == "after the turn"])))
    P(row("long", _sum([t for t in T if t["side"] > 0]))); P(row("short", _sum([t for t in T if t["side"] < 0])))
    P(row("news first seen before the open", _sum([t for t in T if t["why_in"] == "news" and t["t_in"].hour * 60 + t["t_in"].minute <= 571]))); P(row("news first seen inside the session", _sum([t for t in T if t["why_in"] == "news" and t["t_in"].hour * 60 + t["t_in"].minute > 571])))
    for why in ("the close", "turning point", "news the other way"): P(row(f"ended by: {why}", _sum([t for t in T if t["why_out"] == why])))
    opp = [dict(t, pnl=-(t["pnl"] + COST) - COST) for t in T]; P(row("for comparison: every one of these trades taken the OTHER way", _sum(opp)))
    P(""); P("By the kind of the news (trades that went in on the news):"); P(f"| kind | number | made money | average a trade | all added | on US${SIZE:,} a trade, US$ |"); P("|---|---|---|---|---|---|")
    for k, nm in B.FUND.items():
        s = _sum([t for t in T if t["why_in"] == "news" and t["kind"] == k])
        if s["n"]: P(row(f"{k}: {nm}", s))
    # ---- 2. the settings changed: found on every other session, shown on the sessions not used
    print(f"   trying {len(GRID)} ways of setting the same logics (about a minute or two) ...", flush=True); res = []
    for st in GRID:
        a = _sum(run(st, True)); b = _sum(run(st, False)); res.append((st, a, b))
    good = sorted([r for r in res if r[1]["n"] >= 30], key=lambda r: -r[1]["avg"]); both = [r for r in good if r[1]["avg"] > 0 and r[2]["avg"] > 0]; asked = next(r for r in res if r[0] == ASKED)
    P(""); P(f"2. THE SAME LOGICS WITH OTHER SETTINGS. {len(GRID)} ways were tried. Each was judged on every other session ({len(odd)} sessions, 'found on') and then shown on the sessions not used ({len(days) - len(odd)}, 'shown on'). A way that is good on both is worth more than one that is good on the first only.")
    P("| way of trading | found on: trades | average a trade | shown on: trades | average a trade | all added, both |"); P("|---|---|---|---|---|---|")
    for st, a, b in good[:6] + [asked]: P(f"| {name(st)}{' (AS HE DESCRIBED)' if st == ASKED else ''} | {a['n']} | {a['avg']:+.3f}% | {b['n']} | {b['avg']:+.3f}% | {a['tot'] + b['tot']:+.1f}% |")
    P(f"Ways that made money on BOTH halves: {len(both)} of {len(good)}." + (f" The best of them on the first half: {name(both[0][0])}." if both else " None did; see 4 for the part that loses the money."))
    for lab, key in (("moment of going in", "delay"), ("exit at a turn", "k"), ("news of the night", "night")):
        vals = sorted({r[0][key] for r in res}, key=lambda v: (isinstance(v, str), v)); P(f"   Average a trade over all sessions, by {lab}: " + "; ".join(f"{({0.0: 'no exit at a turn'}.get(v, v) if key == 'k' else v)}: {np.mean([(r[1]['tot'] + r[2]['tot']) / max(r[1]['n'] + r[2]['n'], 1) for r in res if r[0][key] == v]):+.3f}%" for v in vals) + ".")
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
    # ---- 4. where the money is made and lost
    first = [t for t in T if t["why_in"] == "news"]; hold = [(t["t_out"] - t["t_in"]).total_seconds() / 60 for t in first]
    P(""); P("4. WHERE IT IS MADE AND LOST (the way he described it).")
    if first:
        w = [t for t in first if t["pnl"] > 0]; l = [t for t in first if t["pnl"] <= 0]
        P(f"   Trades in on the news: {len(first)}; held a middle {np.median(hold):.0f} minutes. Winners: {len(w)}, average {np.mean([t['pnl'] for t in w]) if w else 0:+.2f}%. Losers: {len(l)}, average {np.mean([t['pnl'] for t in l]) if l else 0:+.2f}%.")
        P(f"   The price went the way of the reading in the first 5 minutes after going in on {100.0 * np.mean([1 if (t['side'] * (_minutes(t['tk'], t['day'], False)[1][min(int((t['t_in'] - pd.Timestamp(t['day'] + ' 09:30', tz=NY)).total_seconds() // 60) + 5, len(_minutes(t['tk'], t['day'], False)[1]) - 1)] / t['p_in'] - 1)) > 0 else 0 for t in first if t['t_in'] >= pd.Timestamp(t['day'] + ' 09:30', tz=NY)]):.0f}% of them.")
    json_ok = lambda s: {k: (None if isinstance(v, float) and v != v else v) for k, v in s.items()}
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
            lines.append(f"&rarr; <b>{'LONG' if t['side'] > 0 else 'SHORT'}</b> in at {t['t_in']:%H:%M} ({t['why_in']}) at {t['p_in']:.2f}; out at {t['t_out']:%H:%M} ({t['why_out']}) at {t['p_out']:.2f}: <b>{t['pnl']:+.2f}%</b> after cost = US${t['pnl'] / 100 * SIZE:+,.0f} on US${SIZE:,}."
                         + ((" News on file near this turning point: " + "; ".join(f"{x[0]:%H:%M} [{x[1]}] {esc(x[3][:90])}" for x in nn[:4]) if nn else " No story about the company on file near this turning point.") + (f" The other pool shares moved {t['pool_after']:+.2f}% in the next 30 minutes." if t.get("pool_after") == t.get("pool_after") else "") if t["why_out"] == "turning point" else ""))
        tot = sum(t["pnl"] for t in TT); return f'<div class="card"><b>{esc(tk)}, {day}{title}</b> &mdash; {len(TT)} trades, together {tot:+.2f}% (US${tot / 100 * SIZE:+,.0f})<br>' + "<br>".join(lines) + f'<br>{B._svg(ser, marks, 570, B.close_min(day))}</div>'
    keys = sorted(by); named = [k for k in (("NVDA", "2026-12-16"), ("IBM", "2026-12-08"), ("MU", "2026-12-18")) if k in by or k in F]; tot = {k: sum(t["pnl"] for t in by[k]) for k in keys}; bestk = sorted(keys, key=lambda k: -tot[k])[:6]; worst = sorted(keys, key=lambda k: tot[k])[:6]; rest = [k for k in keys if k not in named + bestk + worst]; rnd.shuffle(rest)
    out = ['<html><head><meta charset="utf-8"><title>The agile trader on real cases</title><style>body{font-family:-apple-system,Helvetica,Arial,sans-serif;max-width:900px;margin:24px auto;line-height:1.45;color:#222}.card{border:1px solid #ccc;border-radius:10px;padding:12px 14px;margin:14px 0;background:#fafafa}.def{background:#eef6ff;border-radius:10px;padding:10px 14px}</style></head><body>',
           f'<h1>The agile trader on real cases</h1><p>Made {datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC. The red line is the share&#39;s own price in % since 09:30 New York. Blue = the index first saw a fundamental story. Green = a trade goes in. Purple = it comes out. This page stays on this computer.</p>',
           '<div class="def"><b>The way of trading drawn here (the founder&#39;s, 2 Jan 2027):</b> in one minute after the first sight of fundamental news, in the direction it is read; news of the night is traded at the open; stay in for the rest of the session; out when fundamental news the other way comes, or when the price comes back from its best level by two of the share&#39;s usual 15-minute moves (a turning point); after a turning point, in the other way (the next slope); out at the close; cost US$50 on US$200,000.</div>',
           "<h2>The cases the founder named</h2>" + "".join(card(k) for k in named), "<h2>The 6 days that made the most</h2>" + "".join(card(k) for k in bestk), "<h2>The 6 days that lost the most</h2>" + "".join(card(k) for k in worst), f"<h2>{min(10, len(rest))} days drawn by lot</h2>" + "".join(card(k) for k in rest[:10]), "</body></html>"]
    PAGE.parent.mkdir(exist_ok=True); PAGE.write_text("\n".join(out), encoding="utf-8")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("cmd", choices=["run"]); a = ap.parse_args(); cmd_run()
