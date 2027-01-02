"""agile_study.py -- WHERE THE AGILE TRADER'S MONEY COMES FROM, AND WHETHER IT IS STILL THERE ON OTHER DATES (TRACK 3.186).

    python -m src.agile_study run      # free; no download beyond the usual refresh of Yahoo's minute prices; stops by itself (about two minutes)

The founder, 2 Jan 2027: a rule that earns is kept as a QUANT rule even when it is too quick for a person to trade; the one thing to make sure of
is that it was not fitted to the past and then does badly in the forward record. He asked for the test to be carried to more dates, share by share.
Three parts, all on files that are already on this computer:
  1. THE MONTH OF THE PRESS (25 sessions, 20 shares). The trades of `agile_trader run`, each result shown beside (a) what simply being long the same
     shares on the same days made with no news at all, (b) the two halves of the sessions, and split by what was known at the moment of going in.
  2. THE FILINGS, MAY 2018 TO NOV 2026. The results releases and the other 8-K events of the AI-chain companies that Claude read in November
     (processed/ai_earnings_scores.csv, processed/ai_events_scores.csv) on the 1-minute prices bought from Databento in November
     (data_provenance/intraday/eq). The same trader in the regular session: a filing made outside the session is traded at the next open.
     With the reading, against the reading, and after the first turning point; by period, by share.
  3. THE RULES TO FREEZE for the forward record (docs/agile_forward_rules.md; written once, never rewritten by this program).
Money first: every line is after the founder's fee board on US$200,000 a trade (src/real_cost.py), nothing else taken off.
Writes docs/agile_study.md, data_provenance/press_index/agile_study.jsonl (one line a run) and processed/agile_study.html (graphs and real cases; this computer only).
"""
from __future__ import annotations
import argparse, bisect, glob, html, json, random
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
import pandas as pd
from src import news_backtest as B, agile_trader as A, real_cost as RC

DOC = Path("docs/agile_study.md"); PAGE = Path("processed/agile_study.html"); RUNS = Path("data_provenance/press_index/agile_study.jsonl"); RULES = Path("docs/agile_forward_rules.md")
EQ = Path("data_provenance/intraday/eq"); RESF = Path("processed/ai_earnings_scores.csv"); EVTF = Path("processed/ai_events_scores.csv")
SIZE = A.SIZE; NY = B.NY; OWN = 0.2; SINCE = "2018-05-03"; PER = (("2018", "2020"), ("2021", "2023"), ("2024", "2026"))
HOLD = dict(delay=1, k=0.0, frac=0.0, bar=5, hold=0, stop=0.0, follow=False, night="open")      # in on the news, out at the close or on news the other way
OPS = ("CUS", "SUP", "PRD", "DEAL", "FIN"); SUR = ("LAW", "MGT", "ECO")      # news about the business itself; news about its surroundings. Results (RES) are kept apart
MARKS = [(0, "09:30"), (15, "09:45"), (30, "10:00"), (60, "10:30"), (90, "11:00"), (150, "12:00"), (210, "13:00"), (270, "14:00"), (330, "15:00"), (389, "15:59")]


def _s(T: list) -> tuple:
    """number of trades, % that made money, average a trade in %, US$ in total on US$200,000 a trade"""
    if not T: return (0, float("nan"), float("nan"), 0.0)
    p = np.array([t["pnl"] for t in T]); return (len(T), float(100.0 * (p > 0).mean()), float(p.mean()), float(p.sum() / 100.0 * SIZE))


def _row(name: str, T: list, parts: list = ()) -> str:
    n, w, a, u = _s(T)
    if not n: return f"| {name} | 0 | | | |" + " |" * len(parts)
    cells = "".join(f" {_s(P)[2]:+.3f}% ({_s(P)[0]}) |" if P else " |" for P in parts)
    return f"| {name} | {n} | {w:.0f}% | {a:+.3f}% | {u:+,.0f} |{cells}"


def _fixed(px: list, side: int, i_out: int, base: dict) -> dict:
    """one trade from the open to minute i_out on the side given, after the fee board"""
    fee, amt = RC.round_trip(px[0], px[i_out], SIZE, short=(side < 0)); gross = side * (px[i_out] / px[0] - 1.0) * 100.0
    return dict(base, side=side, p_in=px[0], p_out=px[i_out], i_out=i_out, fee=fee, pnl=gross - (fee / amt * 100.0 if amt else 0.0))


# ---------------------------------------------------------------- part 1: the month of the press
def _press(P) -> dict:
    from src import gemini_watch as W
    H, _r = B._press_load(); K = [r for r in B._jl(B.KOUT) if r.get("p") == B.KPROMPT]
    if not H or not K: P("PART 1 is left out: the stories or the teacher's reading are not on file."); return {}
    print("Part 1: the month of the press. Listing the stored minute prices (free; Yahoo) ...", flush=True)
    cov = sorted({(tk, d) for tk in W.POOL for d, _a, _b in B._windows(tk) if d <= B.PRESS_LAST} & {(r.get("tk"), r.get("day")) for r in B._jl(B.PDONE)})
    if not cov: P("PART 1 is left out: no session with stored minute prices and downloaded press files on this computer."); return {}
    RT = B._kind_R(H, K); F, _all = A._events(H, RT); days = sorted({d for _t, d in cov}); odd = set(days[0::2]); PXD = {}; PREV = {}
    for tk in W.POOL:
        td = B.tdays(tk)
        for j, d in enumerate(td):
            _t0, px = A._minutes(tk, d, False)
            if px is None: continue
            PXD[(tk, d)] = px
            if j and (tk, td[j - 1]) in PXD: PREV[(tk, d)] = PXD[(tk, td[j - 1])][-1]
    gap = lambda tk, d: (PXD[(tk, d)][0] / PREV[(tk, d)] - 1.0) * 100.0 if (tk, d) in PREV else None
    def poolgap(tk, d):
        v = [gap(x, d) for x in W.POOL if x != tk]; v = [x for x in v if x is not None]; return float(np.mean(v)) if v else None
    def feats(t):
        tk, d = t["tk"], t["day"]; op = pd.Timestamp(f"{d} 09:30", tz=NY); night = [e for e in F[(tk, d)] if e[0] < op]; g = gap(tk, d); pg = poolgap(tk, d); at_open = t["i_in"] == 0
        return dict(t, at_open=at_open, gap=g, gap_agree=None if (g is None or abs(g) < 0.05 or not at_open) else bool(np.sign(g) == t["side"]),
                    mkt_agree=None if (pg is None or not at_open) else bool(np.sign(pg) == t["side"]), n_night=len(night), unan=(abs(sum(e[1] for e in night)) == len(night)) if (night and at_open) else None,
                    grp="results" if t["kind"] == "RES" else "business" if t["kind"] in OPS else "surroundings")
    def run(st):
        T = []
        for tk, d in cov:
            if (tk, d) in F: T += A.simulate(tk, d, F[(tk, d)], st, A._usual(tk).get(d, 0.2))
        return [feats(t) for t in T]
    print("   trading the month two ways (the way drawn on the page, and holding to the close) ...", flush=True); TA = run(A.ASKED); TH = run(HOLD)
    blind = [(k, (PXD[k][-1] / PXD[k][0] - 1.0) * 100.0) for k in cov if k in PXD]; bn = [v for k, v in blind if k in F]; bq = [v for k, v in blind if k not in F]; bo = [v for k, v in blind if k[1] in odd]; be = [v for k, v in blind if k[1] not in odd]
    P(f"## 1. THE MONTH OF THE PRESS ({len(cov)} share-days, sessions {days[0]} to {days[-1]}; {sum(1 for k in cov if k in F)} share-days with fundamental news that has a direction)")
    P("")
    P("**First, with no news at all.** Buying every one of the 20 shares at every open and selling at the close (before fees, which are about US$13 a trade):")
    P(f"- all {len(blind)} share-days: {np.mean([v for _k, v in blind]):+.3f}% a share-day = US${sum(v for _k, v in blind) / 100 * SIZE:+,.0f} on US${SIZE:,} a trade;")
    P(f"- the {len(bn)} share-days that had news: {np.mean(bn):+.3f}% = US${sum(bn) / 100 * SIZE:+,.0f}; the {len(bq)} without: {np.mean(bq):+.3f}% = US${sum(bq) / 100 * SIZE:+,.0f};")
    P(f"- the first half of the sessions (every other session, {len(bo)} share-days): {np.mean(bo):+.3f}% a share-day; the second half ({len(be)}): {np.mean(be):+.3f}%.")
    P("A rule that only earns where this line earns has shown the market's rise, not the news.")
    out = dict(blind_all=float(sum(v for _k, v in blind) / 100 * SIZE), blind_news=float(sum(bn) / 100 * SIZE), blind_odd=float(np.mean(bo)), blind_even=float(np.mean(be)))
    for nm, T, words in (("asked", TA, "THE WAY DRAWN ON THE PAGE (out at a turning point, then with the turn)"), ("hold", TH, "HOLDING TO THE CLOSE (no exit at a turn)")):
        N = [t for t in T if t["why_in"] == "news"]; O = [t for t in N if t["at_open"]]; I = [t for t in N if not t["at_open"]]; hv = lambda X: [[t for t in X if t["day"] in odd], [t for t in X if t["day"] not in odd]]
        P(""); P(f"**{words}.** All trades: {_s(T)[0]}, US${_s(T)[3]:+,.0f}. The trades that went in on the news:"); P(""); P(f"| trades in on the news | number | made money | average a trade | on US${SIZE:,} a trade, US$ | first half: average (number) | second half |"); P("|---|---|---|---|---|---|---|")
        rows = [("all", N), ("news of the night, in at the open", O), ("news inside the session", I), ("long", [t for t in N if t["side"] > 0]), ("short", [t for t in N if t["side"] < 0]),
                ("KIND: results and guidance", [t for t in N if t["grp"] == "results"]), ("KIND: the business itself (customers, supply, products, deals, financing)", [t for t in N if t["grp"] == "business"]), ("KIND: the surroundings (law, management, economy)", [t for t in N if t["grp"] == "surroundings"]),
                ("at the open, KIND: results and guidance", [t for t in O if t["grp"] == "results"]), ("at the open, KIND: the business itself", [t for t in O if t["grp"] == "business"]), ("at the open, KIND: the surroundings", [t for t in O if t["grp"] == "surroundings"]),
                ("at the open: the share opened the way of the reading", [t for t in O if t["gap_agree"] is True]), ("at the open: the share opened against the reading", [t for t in O if t["gap_agree"] is False]),
                ("at the open: the other pool shares opened the way of the reading", [t for t in O if t["mkt_agree"] is True]), ("at the open: the other pool shares opened the other way", [t for t in O if t["mkt_agree"] is False]),
                ("at the open: every story of the night read the same way", [t for t in O if t["unan"] is True]), ("at the open: the stories of the night were mixed", [t for t in O if t["unan"] is False]),
                ("at the open: 1 story in the night", [t for t in O if t["n_night"] == 1]), ("at the open: 2 to 4 stories", [t for t in O if 2 <= t["n_night"] <= 4]), ("at the open: 5 or more stories", [t for t in O if t["n_night"] >= 5])]
        if nm == "asked": rows.append(("(not on the news) in after a turning point", [t for t in T if t["why_in"] == "after the turn"]))
        for lab, X in rows: P(_row(lab, X, hv(X)))
        out[nm] = {lab: dict(zip(("n", "won", "avg", "usd"), _s(X))) for lab, X in rows}
    P(""); P("**By share** (all trades of the share; the way drawn on the page | holding to the close):"); P(""); P("| share | trades | average | US$ | first half | second half | hold: trades | average | US$ | first half | second half |"); P("|---|---|---|---|---|---|---|---|---|---|---|")
    for tk in W.POOL:
        a = [t for t in TA if t["tk"] == tk]; h = [t for t in TH if t["tk"] == tk]
        if not a and not h: continue
        c = lambda X: f"{_s(X)[0]} | {_s(X)[2]:+.3f}% | {_s(X)[3]:+,.0f} | {_s([t for t in X if t['day'] in odd])[2]:+.3f}% | {_s([t for t in X if t['day'] not in odd])[2]:+.3f}%" if X else "0 | | | | "
        P(f"| {tk} | {c(a)} | {c(h)} |")
    # the average path of the trades at the open, in the direction of the reading (for the page)
    out["_paths"] = {g: [float(np.mean([t["side"] * (PXD[(t["tk"], t["day"])][min(i, len(PXD[(t["tk"], t["day"])]) - 1)] / PXD[(t["tk"], t["day"])][0] - 1.0) * 100.0 for t in TH if t["why_in"] == "news" and t["at_open"] and t["grp"] == g] or [0.0])) for i in range(0, 390, 5)] for g in ("results", "business", "surroundings")}
    out["_n"] = {g: sum(1 for t in TH if t["why_in"] == "news" and t["at_open"] and t["grp"] == g) for g in ("results", "business", "surroundings")}
    return out


# ---------------------------------------------------------------- part 2: the filings, May 2018 to Nov 2026
def _eq(tk: str):
    """the regular session of every day of one share from the Databento files: day -> 390 prices (09:30 to 15:59, gaps carry the last price). Meta traded as FB until 9 June 2022"""
    fs = sorted(glob.glob(str(EQ / tk / "*.parquet")))
    if not fs: return None
    try: df = pd.concat([pd.read_parquet(f, columns=["close", "symbol"]) for f in fs]).sort_index()
    except Exception: df = pd.concat([pd.read_parquet(f, columns=["close"]) for f in fs]).sort_index(); df["symbol"] = tk
    if tk == "META": cut = pd.Timestamp("2022-06-09", tz="UTC"); df = df[((df.symbol == "FB") & (df.index < cut)) | ((df.symbol == "META") & (df.index >= cut))]
    s = df["close"]; s = s[~s.index.duplicated(keep="last")].tz_convert(NY); m = s.index.hour * 60 + s.index.minute; s = s[(m >= 570) & (m < 960)]; out = {}
    for d, g in s.groupby(s.index.strftime("%Y-%m-%d")):
        if len(g) >= 100: out[d] = g.reindex(pd.date_range(pd.Timestamp(f"{d} 09:30", tz=NY), periods=390, freq="1min")).ffill().bfill().values.astype(float).tolist()
    return out


def _filings(P) -> dict:
    if not (RESF.exists() and EVTF.exists() and EQ.exists()):
        P("PART 2 is left out: it needs processed/ai_earnings_scores.csv, processed/ai_events_scores.csv and data_provenance/intraday/eq (the November readings and Databento prices) on this computer."); return {}
    E = pd.read_csv(RESF); V = pd.read_csv(EVTF)
    X = pd.concat([E[["ticker", "accepted_ny", "own_stock"]].assign(src="results", event_type="results"), V[["ticker", "accepted_ny", "own_stock", "event_type"]].assign(src="event")], ignore_index=True)
    X["t"] = pd.to_datetime(X.accepted_ny).dt.tz_localize(NY, ambiguous="NaT", nonexistent="NaT"); X = X.dropna(subset=["t"]); X = X[X.t >= pd.Timestamp(SINCE, tz=NY)]
    print(f"Part 2: {len(X):,} filings from May 2018 that Claude read in November. Reading the 1-minute prices of each share (about half a minute) ...", flush=True)
    PX = {}; U = {}; PREV = {}; DAYS = {}
    for tk in sorted(set(X.ticker) | {"QQQ"}):
        d = _eq(tk)
        if d is None: print(f"   {tk}: no 1-minute prices on file -- left out", flush=True); continue
        days = sorted(d); DAYS[tk] = days; per = {}
        for dd in days: x = np.array(d[dd][::15]); per[dd] = (np.abs(x[1:] / x[:-1] - 1.0) * 100.0).tolist(); PX[(tk, dd)] = d[dd]
        for i, dd in enumerate(days):
            v = [y for q in days[max(0, i - 5): i] for y in per[q]]; U[(tk, dd)] = float(np.median(v)) if len(v) >= 20 else 0.25
            if i: PREV[(tk, dd)] = d[days[i - 1]][-1]
        print(f"   {tk}: {len(days):,} sessions, {days[0]} to {days[-1]}", flush=True)
    old = A._minutes; A._minutes = lambda tk, day, pre: (pd.Timestamp(f"{day} 09:30", tz=NY), PX.get((tk, day))); TH = []; TA = []; skipped = 0
    try:
        for tk in sorted(set(X.ticker)):
            if tk not in DAYS: continue
            days = DAYS[tk]; G = {}
            for r in X[X.ticker == tk].itertuples():
                if abs(r.own_stock) < OWN: continue
                d = r.t.strftime("%Y-%m-%d"); j = bisect.bisect_left(days, d)
                if j < len(days) and days[j] == d and r.t.hour * 60 + r.t.minute < 960: day = d
                else:
                    j = bisect.bisect_right(days, d)
                    if j >= len(days) or (pd.Timestamp(days[j]) - pd.Timestamp(d)).days > 5: skipped += 1; continue
                    day = days[j]
                G.setdefault(day, []).append((r.t, 1 if r.own_stock > 0 else -1, str(r.event_type), r.src))
            for day, ev in sorted(G.items()):
                if (tk, day) not in PREV: continue
                g = (PX[(tk, day)][0] / PREV[(tk, day)] - 1.0) * 100.0
                if abs(g) > 35: continue      # a share split between two sessions is not a gap
                src = "results" if any(e[3] == "results" for e in ev) else "event"; extra = dict(gap=g, src=src, etype=ev[0][2], filed=min(e[0] for e in ev).strftime("%Y-%m-%d %H:%M"))
                for st, bag in ((HOLD, TH), (A.ASKED, TA)): bag += [dict(t, **extra) for t in A.simulate(tk, day, ev, st, U[(tk, day)])]
    finally:
        A._minutes = old
    per_of = lambda X1: [[t for t in X1 if a <= t["day"][:4] <= b] for a, b in PER]; hdr = "".join(f" {a}-{b}: average (number) |" for a, b in PER); sep = "|---|---|---|---|---|" + "---|" * len(PER)
    HO = [t for t in TH if t["i_in"] == 0]; R = [t for t in HO if t["src"] == "results"]; Ev = [t for t in HO if t["src"] == "event"]; ag = lambda t: abs(t["gap"]) >= 0.05 and np.sign(t["gap"]) == t["side"]; ng = lambda t: abs(t["gap"]) >= 0.05 and np.sign(t["gap"]) != t["side"]
    P(""); P(f"## 2. THE FILINGS, MAY 2018 TO NOV 2026 ({len({(t['tk'], t['day']) for t in TH})} share-days with a filing that the reader gave a direction; {len(R)} of them results releases; shares: {', '.join(sorted({t['tk'] for t in TH}))})")
    P(""); P("The reader's direction is the plain reading of the filing (good results = up). A filing made outside the session is traded at the next open, the same as the news of the night in part 1.")
    P(""); P("**A. RESULTS RELEASES, in at the open WITH the reading, out at the close:**"); P(""); P(f"| trades | number | made money | average a trade | on US${SIZE:,} a trade, US$ |{hdr}"); P(sep)
    for lab, X1 in (("all", R), ("the reading was UP (long)", [t for t in R if t["side"] > 0]), ("the reading was DOWN (short)", [t for t in R if t["side"] < 0]), ("the share opened the way of the reading, by 1.5% or more", [t for t in R if ag(t) and abs(t["gap"]) >= 1.5]), ("the share opened against the reading", [t for t in R if ng(t)])): P(_row(lab, X1, per_of(X1)))
    P(""); P("**B. THE SAME MORNINGS, in at the open AGAINST the reading:**"); P(""); P(f"| out at | number | made money | average a trade | on US${SIZE:,} a trade, US$ |{hdr}"); P(sep); AG = {}
    for lab, io in (("10:00", 30), ("10:30", 60), ("11:00", 90), ("the close", 389)):
        AG[lab] = [_fixed(PX[(t["tk"], t["day"])], -t["side"], io, dict(tk=t["tk"], day=t["day"], read=t["side"], gap=t["gap"], filed=t["filed"])) for t in R]; P(_row(lab, AG[lab], per_of(AG[lab])))
    F1 = AG["10:30"]; P(_row("out at 10:30, the reading was UP (so short)", [t for t in F1 if t["read"] > 0], per_of([t for t in F1 if t["read"] > 0]))); P(_row("out at 10:30, the reading was DOWN (so long)", [t for t in F1 if t["read"] < 0], per_of([t for t in F1 if t["read"] < 0])))
    P(""); P("**C. THE SAME MORNINGS, the way drawn on the page (in with the reading, out at the first turning point, then in WITH THE TURN):**"); P(""); P(f"| trades | number | made money | average a trade | on US${SIZE:,} a trade, US$ |{hdr}"); P(sep)
    RA = [t for t in TA if t["src"] == "results"]; first = [t for t in RA if t["why_in"] == "news"]; turn = [t for t in RA if t["why_in"] == "after the turn"]
    P(_row("first trade: in with the reading at the open", first, per_of(first))); P(_row("second trade: in after the turning point, with the turn", turn, per_of(turn)))
    if turn: P(""); P(f"The first turning point came a middle {int(np.median([t['i_in'] for t in turn]))} minutes after the open; before 10:30 on {100 * np.mean([t['i_in'] <= 60 for t in turn]):.0f}% of these mornings.")
    P(""); P("**D. What the share did from the open to the close on results mornings, by how it opened and how the filing read (before fees, average in %):**"); P(""); P("| the share opened | the reading was UP: number | open to 10:30 | open to close | the reading was DOWN: number | open to 10:30 | open to close |"); P("|---|---|---|---|---|---|---|")
    raw = lambda t, i: (PX[(t["tk"], t["day"])][i] / PX[(t["tk"], t["day"])][0] - 1.0) * 100.0
    for lab, cond in (("up by 1.5% or more", lambda g: g >= 1.5), ("between -1.5% and +1.5%", lambda g: -1.5 < g < 1.5), ("down by 1.5% or more", lambda g: g <= -1.5)):
        u = [t for t in R if cond(t["gap"]) and t["side"] > 0]; d = [t for t in R if cond(t["gap"]) and t["side"] < 0]; c = lambda X1: f"{len(X1)} | {np.mean([raw(t, 60) for t in X1]):+.2f}% | {np.mean([raw(t, 389) for t in X1]):+.2f}%" if X1 else "0 | | "
        P(f"| {lab} | {c(u)} | {c(d)} |")
    P(""); P("**E. OTHER EVENTS (8-K filings that are not results), in at the open WITH the reading:**"); P(""); P(f"| trades | number | made money | average a trade | on US${SIZE:,} a trade, US$ |{hdr}"); P(sep)
    EA = [t for t in TA if t["src"] == "event" and t["why_in"] == "news" and t["i_in"] == 0]
    for lab, X1 in (("out at the close", Ev), ("the way drawn on the page, first trade", EA), ("out at the close: long", [t for t in Ev if t["side"] > 0]), ("out at the close: short", [t for t in Ev if t["side"] < 0])): P(_row(lab, X1, per_of(X1)))
    for et in sorted({t["etype"] for t in Ev}):
        X1 = [t for t in Ev if t["etype"] == et]
        if len(X1) >= 10: P(_row(f"out at the close: {et}", X1, per_of(X1)))
    P(""); P("**F. By share, results mornings** (against the reading, out at 10:30 | the second trade, with the turn):"); P(""); P("| share | against the reading to 10:30: number | average | US$ | with the turn: number | average | US$ |"); P("|---|---|---|---|---|---|---|")
    for tk in sorted({t["tk"] for t in R}):
        a = [t for t in F1 if t["tk"] == tk]; b = [t for t in turn if t["tk"] == tk]; P(f"| {tk} | {_s(a)[0]} | {_s(a)[2]:+.3f}% | {_s(a)[3]:+,.0f} | {_s(b)[0]} | " + (f"{_s(b)[2]:+.3f}% | {_s(b)[3]:+,.0f} |" if b else " | |"))
    ctl = [(np.sign(PX[k][0] / PREV[k] - 1.0) * (PX[k][-1] / PX[k][0] - 1.0) * 100.0, abs(PX[k][0] / PREV[k] - 1.0) * 100.0, (PX[k][-1] / PX[k][0] - 1.0) * 100.0) for k in PX if k[0] != "QQQ" and k in PREV and abs(PX[k][0] / PREV[k] - 1.0) < 0.35]
    P(""); P(f"**G. With no news at all: every session of these shares, May 2018 to Nov 2026 ({len(ctl):,} share-days, before fees).** Long from the open to the close: {np.mean([c[2] for c in ctl]):+.3f}% a share-day. Going the way the share opened, when it opened 1.5% or more away from the close before: {np.mean([c[0] for c in ctl if c[1] >= 1.5]):+.3f}% ({sum(1 for c in ctl if c[1] >= 1.5):,} share-days). So an ordinary morning shows no such move: what tables A to D show belongs to the mornings after results.")
    paths = {"up": [float(np.mean([raw(t, i) for t in R if t["side"] > 0] or [0.0])) for i in range(0, 390, 5)], "down": [float(np.mean([raw(t, i) for t in R if t["side"] < 0] or [0.0])) for i in range(0, 390, 5)]}
    cases = sorted(F1, key=lambda t: -t["pnl"]); rnd = random.Random(20270102); rest = cases[3:-3]; rnd.shuffle(rest)
    return dict(with_close=dict(zip(("n", "won", "avg", "usd"), _s(R))), against={k: dict(zip(("n", "won", "avg", "usd"), _s(v))) for k, v in AG.items()}, turn=dict(zip(("n", "won", "avg", "usd"), _s(turn))), first=dict(zip(("n", "won", "avg", "usd"), _s(first))),
                events_close=dict(zip(("n", "won", "avg", "usd"), _s(Ev))), _paths=paths, _n=dict(up=sum(1 for t in R if t["side"] > 0), down=sum(1 for t in R if t["side"] < 0)),
                _cases=[("made the most", t, PX[(t["tk"], t["day"])]) for t in cases[:3]] + [("lost the most", t, PX[(t["tk"], t["day"])]) for t in cases[-3:]] + [("drawn by lot", t, PX[(t["tk"], t["day"])]) for t in rest[:6]])


# ---------------------------------------------------------------- part 3: the rules to freeze
RULES_TEXT = """# The agile trader: rules frozen for the forward record

Frozen on {day} (TRACK 3.186), before the first session of 2027 (Monday 4 January). This file is written once; the program never rewrites it.
What was seen before freezing is in docs/agile_study.md (the month of the press, 25 Nov to 31 Dec 2026; the filings, May 2018 to Nov 2026).
Each rule is traded with US$200,000 a trade; cost = the founder's fee board. Read on 31 March and on 30 June 2027 (the founder's dates).
A rule passes when, on the new sessions only, its trades together have made money after the fee board AND more than half of them made money.

| rule | for whom | when | what is done | seen before freezing |
|---|---|---|---|---|
| R1. The morning after results, against the reading | QUANT | a company of the list filed its results (8-K item 2.02) outside the session and the reader gave the filing a direction (own-stock score of 0.2 or more, either sign) | at the next open take the side AGAINST the reading; out at 10:30 New York | {r1} |
| R2. The morning after results, with the turn | SUBJECTIVE and QUANT | the same mornings | do not go in at the open; watch the move in the direction of the reading; at its first turning point (looked at every 5 minutes, not in the first 15; the price has come back from its best level by 4 usual 15-minute moves and by a third of the gain) go in WITH THE TURN; out at the next turning point or the close | {r2} |
| R3. News of the night about the business itself (customers, supply, products, deals, financing), with the reading | QUANT and SUBJECTIVE; CANDIDATE | the press index first saw such a story between the close before and the open, read with a direction | in at the open in the direction of the reading; out at a turning point (same definition), on news the other way, or at the close; only this first trade is counted | {r3} |
| R4. News of the night about the surroundings (law and regulation, management, economy), with the reading | CONTROL: expected to LOSE | the same, for these kinds | the same trade | {r4} |

R1 and R2 have eight and a half years behind them. R3 and R4 have one month behind them and are frozen to find out, not because they are known.
Not frozen, because the longer record did not show it again: 'the share opened the way of the reading', 'the other shares opened the same way', and any list of 'shares that work' taken from the one month.
"""


def _graph(title: str, series: list, note: str) -> str:
    return f'<div class="card"><b>{html.escape(title)}</b><br>{B._svg(series, [], 570, 960)}<br><span style="font-size:13px">{note}</span></div>'


def cmd_run():
    L = []
    def P(x=""): print(x, flush=True); L.append(x)
    P(f"# THE AGILE TRADER: WHERE THE MONEY COMES FROM, AND WHETHER IT IS THERE ON OTHER DATES. Run {datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC. Every line after the founder's fee board on US${SIZE:,} a trade."); P("")
    one = _press(P); two = _filings(P); P(""); P("## 3. THE RULES FROZEN FOR THE FORWARD RECORD")
    f = lambda d: f"{d['n']} trades, {d['won']:.0f}% made money, {d['avg']:+.3f}% a trade, US${d['usd']:+,.0f}" if d and d.get("n") else "not measured on this computer"
    if RULES.exists(): P(f"{RULES} is already on file and is not rewritten.")
    elif not (one.get("asked") and two.get("against")): P(f"{RULES} is NOT written: one of the two parts could not be measured on this computer (see above). Run again when the files are there.")
    else:
        a = one.get("asked", {}); RULES.write_text(RULES_TEXT.format(day=f"{datetime.now(timezone.utc):%Y-%m-%d}", r1="May 2018 to Nov 2026: " + f(two.get("against", {}).get("10:30")), r2="May 2018 to Nov 2026: " + f(two.get("turn")),
                                                                    r3="25 Nov to 31 Dec 2026: " + f(a.get("at the open, KIND: the business itself")), r4="25 Nov to 31 Dec 2026: " + f(a.get("at the open, KIND: the surroundings"))), encoding="utf-8"); P(f"Written once: {RULES} (four rules; read on 31 March and 30 June 2027).")
    DOC.write_text("\n".join(L) + "\n", encoding="utf-8"); RUNS.parent.mkdir(parents=True, exist_ok=True)
    with RUNS.open("a", encoding="utf-8") as fh: fh.write(json.dumps(dict(at=datetime.now(timezone.utc).isoformat(timespec="seconds"), press={k: v for k, v in one.items() if not k.startswith("_")}, filings={k: v for k, v in two.items() if not k.startswith("_")})) + "\n")
    # the page: graphs and real cases
    xs = list(range(570, 960, 5)); out = ['<html><head><meta charset="utf-8"><title>The agile trader: the study</title><style>body{font-family:-apple-system,Helvetica,Arial,sans-serif;max-width:900px;margin:24px auto;line-height:1.45;color:#222}.card{border:1px solid #ccc;border-radius:10px;padding:12px 14px;margin:14px 0;background:#fafafa}</style></head><body>',
                                             f"<h1>The agile trader: the study</h1><p>Made {datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC. Every line is the share's own price in % since 09:30 New York. This page stays on this computer.</p>"]
    if two:
        out.append(_graph("The morning after results, May 2018 to Nov 2026: what the share did from the open, on average", [(f"the filing read UP ({two['_n']['up']} mornings)", "#27ae60", list(zip(xs, two["_paths"]["up"]))), (f"the filing read DOWN ({two['_n']['down']} mornings)", "#c0392b", list(zip(xs, two["_paths"]["down"])))],
                          "Green: mornings after results that read as good. Red: mornings after results that read as bad. If the plain reading were right from the open, green would rise and red would fall."))
        out.append("<h2>Actual days from the price files: the first session after a company published its quarterly results</h2><p>On each day the trade shown takes the side OPPOSITE to the reader (the reader read the results as UP: the trade is short; as DOWN: long), in at the open, out at 10:30. The results had come out the evening before or before the open, so at 09:30 they are hours old.</p>")
        for why, t, px in two["_cases"]:
            ser = [(t["tk"], "#c0392b", [(570 + i, (p / px[0] - 1.0) * 100.0) for i, p in enumerate(px)])]
            out.append(f'<div class="card"><b>{t["tk"]}, {t["day"]}</b> ({why}) &mdash; results filed {t["filed"]} New York, read as <b>{"UP" if t["read"] > 0 else "DOWN"}</b>; the share opened {t["gap"]:+.2f}% from the close before.<br>&rarr; <b>{"SHORT" if t["side"] < 0 else "LONG"}</b> in at 09:30 at {t["p_in"]:.2f}; out at 10:30 at {t["p_out"]:.2f}: <b>{t["pnl"]:+.2f}%</b> after cost = US${t["pnl"] / 100 * SIZE:+,.0f} on US${SIZE:,} (fees US${t["fee"]:.2f}). Held to the close instead: {(-t["read"]) * (px[-1] / px[0] - 1.0) * 100.0:+.2f}%.<br>{B._svg(ser, [(570, "in", "#27ae60"), (630, "out", "#8e44ad")], 570, 960)}</div>')
    if one.get("_paths"):
        col = {"results": "#8e44ad", "business": "#27ae60", "surroundings": "#c0392b"}; nm = {"results": "results and guidance", "business": "the business itself", "surroundings": "the surroundings (law, management, economy)"}
        out.append(_graph("The month of the press: news of the night traded at the open, average move in the direction of the reading", [(f"{nm[g]} ({one['_n'][g]} trades)", col[g], list(zip(xs, one["_paths"][g]))) for g in ("business", "surroundings", "results")], "A line above zero: the share went the way the news was read. Below zero: it went the other way."))
    out.append("</body></html>"); PAGE.parent.mkdir(exist_ok=True); PAGE.write_text("\n".join(out), encoding="utf-8")
    print(f"-> {DOC}, {RUNS} (one line a run, kept), {PAGE} (graphs and real cases; on this computer only). Open it with:  open {PAGE}", flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("cmd", choices=["run"]); ap.parse_args(); cmd_run()
