"""speed_test.py -- test SP-1 (TRACK 3.148): how many basis points are gone by the time the engine acts?

The founder's question (30 Nov 2026): 'suppose we buy in the minute the news is published, will this significantly boost our gain, assuming that we know
the buy and sell direction the moment we saw the news title ... a backtest only, using the analysed long/short result from our engine'.

So: the DIRECTION is the engine's own reading, taken as known at once (the sign of the score Claude gave the text; nothing is read again, no cost).
Only the ENTRY MINUTE changes. Every trade is in the company's own stock and is sold at the SAME minute (60 or 120 minutes after the news), so a late
entry simply gets what is left of the move.

  minute 0  = the last price BEFORE the minute of the news. Nobody can trade at it; it is shown as the ceiling.
  minute 1  = the first price a machine that reacts within the minute can get.
  minute d  = entering d minutes after the news (2, 3, 5, 10, 15, 30, 60).

Five sets of past news, all with the engine's score on disk:
  results, clock = the news wire's minute (the matched releases of TRACK 3.66), direction = own-stock score / = market score
  results, clock = the SEC's stamp (every results release from May 2018),          direction = own-stock score / = market score
  other company events (material 0.2 or more), clock = the SEC's stamp,            direction = own-stock score

Three tables per set:  (1) THE PATH: the average move in the scored direction from just before the news to each minute (30 minutes before to 120 after);
(2) WHAT AN ENTRY AT MINUTE d EARNS when sold at minute 60 and 120;  (3) LOST BY WAITING: the move between minute 1 and minute d.
Chance, for table 3: the directions are flipped at random 2,000 times (if the score knew nothing, waiting would cost nothing on average).
VERDICT: one, on all cells of table 3 together: how often the strongest cell of a draw is at least as strong as the strongest real cell. Under 0.05 = waiting costs more than luck.
Last part: the listener's own measured delays (docs/live_news_log.md: published -> seen, seen -> scored) are placed on the same scale.

    python -m src.speed_test run      # free; no download, nothing read by a paid model; about a minute
"""
from __future__ import annotations
import argparse
from pathlib import Path
import numpy as np, pandas as pd

PATH = [-30, -15, -5, 0, 1, 2, 3, 5, 10, 15, 30, 60, 120]; DELAYS = [0, 1, 2, 3, 5, 10, 15, 30, 60]; EXITS = [60, 120]; WAIT = [2, 3, 5, 10, 15, 30, 60]; NDRAW = 2000; FIRST, LAST = 240, 1199; MIN_N = 30; START = "2018-05-01"; DOCS = Path("docs"); SRC: dict = {}


def _paths(B, ev: pd.DataFrame) -> np.ndarray:
    """rows = events, columns = PATH minutes: the move from the last price before the news to that minute, in the scored direction, basis points"""
    from src.ai_chain_test import SPLIT
    out = np.full((len(ev), len(PATH)), np.nan)
    for i, r in enumerate(ev.itertuples()):
        if r.sym not in B.d or r.date not in B.d[r.sym] or r.sign == 0: continue
        p0 = B.p(r.sym, r.date, r.t0)
        if not (np.isfinite(p0) and p0 > 0): continue
        for j, m in enumerate(PATH):
            mm = r.t0 + m
            if mm < FIRST or mm > LAST: continue
            p = B.p(r.sym, r.date, mm)
            if np.isfinite(p) and p > 0:
                x = np.log(p / p0) * 1e4
                if abs(x) < SPLIT: out[i, j] = r.sign * x
    return out


def _listener():
    """the listener's measured delays, seconds: (published -> seen, seen -> scored) of every live item"""
    f = DOCS / "live_news_log.md"; a = []; b = []; SRC.clear()
    if not f.exists(): return a, b
    for ln in f.read_text().splitlines():
        c = ln.split("|")
        if not ln.startswith("| 20") or len(c) < 9 or "DRILL" in c[4]: continue
        try: x = int(c[6].strip().split()[0]); y = int(c[7].strip().split()[0])
        except Exception: continue
        a.append(x); b.append(y); SRC.setdefault(c[5].strip().split(":")[0], []).append(x / 60.0)
    return a, b


def cmd_run(ndraw=NDRAW):
    from src.ai_chain_test import load_book, _load
    from src import wire_history as WH
    S, E = _load(); S = S[S.stamp >= START].copy(); E = E[(E.stamp >= START) & (E.material >= 0.2)].copy()
    M, _ = WH.matched(); M = M[M.sec_time >= START].copy(); M["sym"] = M.ticker; M["date"] = M.wire_time.dt.normalize(); M["t0"] = M.wire_time.dt.hour * 60 + M.wire_time.dt.minute
    def mk(D, col): X = D[["sym", "date", "t0"]].copy(); X["sign"] = np.sign(pd.to_numeric(D[col], errors="coerce").fillna(0).to_numpy()); return X.reset_index(drop=True)
    SETS = {"results, the news wire's minute, direction = own-stock score": mk(M, "own_stock"), "results, the news wire's minute, direction = market score": mk(M, "market"),
            "results, the SEC's stamp, direction = own-stock score": mk(S, "own_stock"), "results, the SEC's stamp, direction = market score": mk(S, "market"),
            "other company events (material 0.2+), the SEC's stamp, direction = own-stock score": mk(E, "own_stock")}
    need = {}
    for X in SETS.values():
        for r in X.itertuples(): need.setdefault(r.sym, set()).add(r.date)
    print(f"Loading the minute prices of {len(need)} stocks for the days of {sum(len(X) for X in SETS.values()):,} news items (five sets, the same release can be in more than one) ...")
    B = load_book(need); rng = np.random.default_rng(20261130); jp = {m: j for j, m in enumerate(PATH)}; f1 = lambda v: "n/a" if v != v else f"{v:+.1f}"
    L = ["# Test SP-1: how many basis points are gone by the time the engine acts?", "", "Fixed in TRACK 3.148 before running. The direction of every trade is the engine's own reading of the text, taken as known the instant the news is out; only the entry minute changes. "
         "Own stock, 1-minute prices of the Nasdaq exchange (04:00 to 20:00 New York), basis points (1 bp = 0.01%), BEFORE cost. Minute 0 is the last price before the news -- nobody can trade at it. "
         "After-hours trading costs more than in the day; the earlier tests assumed 10 bp for a round trip in a stock (an assumption).", ""]
    cells = []; Z = []; summary = []
    for name, X in SETS.items():
        P = _paths(B, X); ok = np.isfinite(P[:, jp[1]]); n = int(ok.sum())
        if n < MIN_N: L += [f"## {name}", "", f"Only {n} items with prices: too few.", ""]; print(f"{name}: only {n} items with prices -- too few"); continue
        L += [f"## {name}", "", f"{n} news items with a price at minute 1.", "", "**1. The path: average move in the scored direction, from the last price before the news to each minute**", "", "| minute | " + " | ".join(str(m) for m in PATH) + " |", "|---|" + "---|" * len(PATH),
              "| average bp | " + " | ".join(f1(np.nanmean(P[:, jp[m]])) for m in PATH) + " |", "| items | " + " | ".join(str(int(np.isfinite(P[:, jp[m]]).sum())) for m in PATH) + " |", ""]
        L += ["**2. What an entry at minute d earns when sold at minute 60 / minute 120** (average bp; in brackets: the share of trades that won; then what is kept of the minute-1 entry)", "", "| enter at minute | sold at minute 60 | sold at minute 120 |", "|---|---|---|"]
        keep = {}
        for d in DELAYS:
            row = []
            for x in EXITS:
                if d >= x: row.append(""); continue
                both = np.isfinite(P[:, jp[d]]) & np.isfinite(P[:, jp[x]]) & np.isfinite(P[:, jp[1]]); g = P[both, jp[x]] - P[both, jp[d]]; g1 = P[both, jp[x]] - P[both, jp[1]]
                if both.sum() < MIN_N: row.append("too few"); continue
                k = float(g.mean() / g1.mean()) if abs(g1.mean()) > 1e-9 else np.nan; keep[(d, x)] = (float(g.mean()), k, int(both.sum())); row.append(f"{f1(g.mean())} ({(g > 0).mean():.0%} of {int(both.sum())}); keeps {k:.0%}" if d != 1 else f"{f1(g.mean())} ({(g > 0).mean():.0%} of {int(both.sum())})")
            L.append(f"| {d}{' (nobody can)' if d == 0 else ''} | " + " | ".join(row) + " |")
        L += ["", "**3. Lost by waiting: the move between minute 1 and minute d, in the scored direction** (a plus = that much was missed by entering at d instead of 1)", "", "| waited until minute | items | average bp missed | missed on, % of items | chance (this cell alone) |", "|---|---|---|---|---|"]
        flips = rng.choice([-1.0, 1.0], size=(ndraw, len(X)))
        for d in WAIT:
            both = np.isfinite(P[:, jp[d]]) & np.isfinite(P[:, jp[1]]); g = P[:, jp[d]] - P[:, jp[1]]
            if both.sum() < MIN_N: continue
            gv = g[both]; mean = float(gv.mean()); dm = (flips[:, both] * gv).mean(axis=1); sd = float(dm.std()); z = mean / sd if sd > 0 else 0.0; p = float((np.sum(np.abs(dm) >= abs(mean)) + 1) / (ndraw + 1))
            cells.append(dict(set=name, wait=d, n=int(both.sum()), bp=mean, share=float((gv > 0).mean()), z=z, chance=p)); Z.append(dm / sd if sd > 0 else dm * 0)
            L.append(f"| {d} | {int(both.sum())} | {f1(mean)} | {(gv > 0).mean():.0%} | {p:.4f} |")
        L.append(""); summary.append((name, n, P, keep))
        print(f"{name}  ({n} items)")
        print("    path, average bp from just before the news: " + " | ".join(f"min {m}: {f1(np.nanmean(P[:, jp[m]]))}" for m in PATH))
        print("    entry -> sold at minute 60: " + " | ".join(f"enter {d}: {f1(keep[(d, 60)][0])} bp" + (f" (keeps {keep[(d, 60)][1]:.0%})" if d > 1 else "") for d in DELAYS if (d, 60) in keep))
    if not cells: print("no set had enough items with prices"); return
    C = pd.DataFrame(cells); mx = np.max(np.abs(np.vstack(Z)), axis=0); top = float(C.z.abs().max()); pg = float((np.sum(mx >= top) + 1) / (ndraw + 1)); lim = float(np.quantile(mx, 0.95)); C["passes_grid_limit"] = C.z.abs() >= lim
    ok = C[C.passes_grid_limit]
    L[3:3] = [f"**Verdict, all {len(C)} 'lost by waiting' cells together: the strongest would be matched by luck in {pg:.1%} of draws -> {'WAITING COSTS MORE THAN LUCK' if pg < 0.05 else 'not more than luck'}. Cells that pass on their own after counting all cells: {len(ok)}.**", ""]
    if len(ok): L[5:5] = ["| set | waited until minute | items | average bp missed |", "|---|---|---|---|"] + [f"| {r.set} | {r.wait} | {r.n} | {f1(r.bp)} |" for r in ok.itertuples()] + [""]
    a, b = _listener()
    if a:
        A = np.array(a) / 60.0; Bs = np.array(b)
        L += ["## Where the listener stands today (its own log, `docs/live_news_log.md`)", "", f"{len(a)} live items. From publication to the listener SEEING the item: middle {np.median(A):.0f} minutes; within 2 minutes on {(A <= 2).mean():.0%}, within 10 minutes on {(A <= 10).mean():.0%}, later than an hour on {(A > 60).mean():.0%}. "
              f"From seeing it to the score being READY: middle {np.median(Bs):.0f} seconds, longest {Bs.max():.0f} seconds.", "", "So the reading is not what takes the time; SEEING the item is. An item seen after an hour is past every entry in the tables above."]
        L += ["", "| first source | items | published -> seen, middle, minutes | within 2 minutes | later than an hour |", "|---|---|---|---|---|"] + [f"| {k} | {len(v)} | {np.median(v):.0f} | {np.mean(np.array(v) <= 2):.0%} | {np.mean(np.array(v) > 60):.0%} |" for k, v in sorted(SRC.items(), key=lambda kv: -len(kv[1]))]
        for k, v in sorted(SRC.items(), key=lambda kv: -len(kv[1])): print(f"    by source | {k}: {len(v)} items, middle {np.median(v):.0f} minutes, within 2 minutes on {np.mean(np.array(v) <= 2):.0%}, later than an hour on {np.mean(np.array(v) > 60):.0%}")
        print(f"The listener's own log, {len(a)} live items: published -> seen, middle {np.median(A):.0f} minutes (within 2 minutes on {(A <= 2).mean():.0%}, within 10 on {(A <= 10).mean():.0%}, later than an hour on {(A > 60).mean():.0%}); seen -> scored, middle {np.median(Bs):.0f} seconds")
    L += ["", "What this cannot say: prices are 1-minute closes on one exchange; after hours there are few trades, so a real order of size would move the price and pay a wide spread; the wire's minute is exact to one minute, so 'minute 1' can be up to 119 seconds after the true release. "
          "The direction is the engine's reading of the FULL text; whether a headline alone gives the same direction is a separate test (it needs reading, which costs Anthropic credit).", "Sources: SEC EDGAR and the news-wire times of TRACK 3.66 (public); Databento XNAS.ITCH 1-minute prices (licensed, not uploaded); the engine's scores (`processed/`, not uploaded)."]
    (DOCS / "speed_test.md").write_text("\n".join(L) + "\n"); C.to_csv(DOCS / "speed_test.csv", index=False)
    print(f"VERDICT, {len(C)} 'lost by waiting' cells: chance {pg:.4f} -> {'WAITING COSTS MORE THAN LUCK' if pg < 0.05 else 'not more than luck'}; cells that pass on their own: {len(ok)}")
    for r in C.reindex(C.z.abs().sort_values(ascending=False).index).head(10).itertuples(): print(f"    {'passes' if r.passes_grid_limit else 'no    '} | waited until minute {r.wait}: {f1(r.bp)} bp missed, on {r.share:.0%} of {r.n} items, chance {r.chance:.4f} | {r.set}")
    print("-> docs/speed_test.md, docs/speed_test.csv")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("cmd", choices=["run"]); ap.parse_args(); cmd_run()
