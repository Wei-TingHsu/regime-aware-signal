"""expectation_retest.py -- J24: is news traded against what was already in the price, and not only by what it says?

Founder, 23 Dec 2026: 'S.6088 was originally more strict on the export control, and now the criteria has lower down alot, hence that is why i
believe this is taken as relief. Remember this expectation logic and try to apply this logic to the past tests and re-verify them, because i
think some of the readings follow your way of defining the fall, whereas human traders take it as a relief this way.'

The reader scores what an item SAYS (own stock, -1 to +1). It does not know what the market expected before the item. This retest adds the one
measure of expectation that exists for every past item at no cost: what the share had ALREADY DONE against the chip fund in the sessions before.
The founder's logic as two statements that can fail:
  RELIEF         bad news after the share already fell reacts BETTER than bad news that comes without a fall before it.
  SELL THE NEWS  good news after the share already rose reacts WORSE than good news that comes without a rise before it.
Unit: one company on one reaction session (the first session that closes after the item; the strongest score of that company and session).
Before = the share against the chip fund (SMH) over the 3, 5 or 10 sessions ending at the last close before the item. After = the same measure
from that close to the close of the reaction session (1 session), and to the next two closes. Every fixed number is a grid: score limit 0.2,
0.3, 0.5; sessions before 3, 5, 10; move before 3%, 5%, 8%; sessions after 1, 2, 3 = 81 cells, judged together: the 'before' moves are mixed at
random among the items 2,000 times, and each statement passes only if the whole grid is stronger than 95% of the mixes. Registered in TRACK
3.160 before the first run. Free; files on this disk only; no model is asked.

    python -m src.expectation_retest run        # -> docs/expectation_retest.md, docs/expectation_retest.json
"""
from __future__ import annotations
import argparse, json, time
from pathlib import Path
import numpy as np, pandas as pd

THR = [0.2, 0.3, 0.5]; LOOK = [3, 5, 10]; LIM = [3.0, 5.0, 8.0]; HOR = [1, 2, 3]; CENTRE = (0.3, 5, 5.0, 1); DRAWS = 2000; SEED = 20261223; MIN_N = 20; MIN_DAYS = 30; FUND = "SMH"
DOC = Path("docs/expectation_retest.md"); OUTJ = Path("docs/expectation_retest.json")


def _load():
    from src.selloff_study import _px
    from src.selloff_news_after import _naive_ny
    P = _px(); SC = []
    for f, kind in ((Path("processed/ai_earnings_scores.csv"), "results"), (Path("processed/ai_events_scores.csv"), "event")):
        if f.exists():
            a = pd.read_csv(f); a["accepted_ny"] = _naive_ny(a["accepted_ny"]); a["own_stock"] = pd.to_numeric(a.get("own_stock"), errors="coerce"); a["kind"] = kind; SC.append(a[["ticker", "accepted_ny", "own_stock", "kind"]].dropna())
    if not SC: raise SystemExit("no scored items on this disk (processed/ai_earnings_scores.csv, processed/ai_events_scores.csv)")
    if FUND not in P: raise SystemExit(f"no prices of {FUND} on this disk")
    return pd.concat(SC, ignore_index=True), P


def build(SC: pd.DataFrame, P: dict) -> pd.DataFrame:
    """one row per company and reaction session: the score read from the item, the move already made before it, the reaction after it"""
    f = P[FUND].close; rows = []
    for tk, g in SC.groupby("ticker"):
        d = P.get(tk)
        if d is None: continue
        c = d.close.dropna(); ix = pd.DatetimeIndex(c.index).tz_localize(None).normalize() if pd.DatetimeIndex(c.index).tz is not None else pd.DatetimeIndex(c.index).normalize()
        fc = f.reindex(c.index).ffill().to_numpy(float); cv = c.to_numpy(float); closes = (ix + pd.Timedelta(hours=16)).values
        for r in g.itertuples():
            j = int(np.searchsorted(closes, pd.Timestamp(r.accepted_ny).to_datetime64(), side="right"))      # the first session that closes after the item
            if j < max(LOOK) + 1 or j + max(HOR) - 1 >= len(cv): continue
            row = dict(ticker=tk, day=ix[j], score=float(r.own_stock), kind=r.kind)
            for k in LOOK: row[f"pre{k}"] = ((cv[j - 1] / cv[j - 1 - k] - 1) - (fc[j - 1] / fc[j - 1 - k] - 1)) * 100
            for h in HOR: row[f"post{h}"] = ((cv[j + h - 1] / cv[j - 1] - 1) - (fc[j + h - 1] / fc[j - 1] - 1)) * 100
            rows.append(row)
    T = pd.DataFrame(rows).replace([np.inf, -np.inf], np.nan).dropna()
    if T.empty: raise SystemExit("no scored item could be joined to prices")
    keep = T.assign(a=T.score.abs()).sort_values("a", ascending=False).drop_duplicates(["ticker", "day"]).index      # one item per company and session: the strongest score
    return T.loc[keep].sort_values(["day", "ticker"]).reset_index(drop=True)


def _z(a: np.ndarray, b: np.ndarray):
    if len(a) < MIN_N or len(b) < MIN_N: return np.nan, np.nan
    g = a.mean() - b.mean(); se = np.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b)); return g, (g / se if se > 0 else np.nan)


def grid(T: pd.DataFrame, order=None) -> dict:
    """the two gaps in each of the 81 cells; with `order` the moves before are handed to other items (the mix)"""
    s = T.score.to_numpy(); out = {}
    for k in LOOK:
        pre = T[f"pre{k}"].to_numpy(); pre = pre if order is None else pre[order]
        for thr in THR:
            bad = s <= -thr; good = s >= thr
            for lim in LIM:
                fell = pre <= -lim; rose = pre >= lim
                for h in HOR:
                    post = T[f"post{h}"].to_numpy(); ga, za = _z(post[bad & fell], post[bad & ~fell]); gb, zb = _z(post[good & ~rose], post[good & rose])
                    out[(thr, k, lim, h)] = (ga, za, int((bad & fell).sum()), int((bad & ~fell).sum()), gb, zb, int((good & rose).sum()), int((good & ~rose).sum()))
    return out


def cmd_run():
    t0 = time.time(); SC, P = _load(); T = build(SC, P); G = grid(T); rng = np.random.default_rng(SEED)
    SA = np.nansum([v[1] for v in G.values()]); SB = np.nansum([v[5] for v in G.values()]); na = sum(np.isfinite(v[1]) for v in G.values()); nb = sum(np.isfinite(v[5]) for v in G.values()); ca = cb = 0
    for _ in range(DRAWS):
        g = grid(T, rng.permutation(len(T))); ca += np.nansum([v[1] for v in g.values()]) >= SA; cb += np.nansum([v[5] for v in g.values()]) >= SB
    pa, pb = ca / DRAWS * 100, cb / DRAWS * 100; thr, k, lim, h = CENTRE; s = T.score; pre = T[f"pre{k}"]
    face = np.where(s <= -thr, "bad", np.where(s >= thr, "good", "neither")); bef = np.where(pre <= -lim, "already fell", np.where(pre >= lim, "already rose", "neither"))
    L = ["# J24: is news traded against what was already in the price?", "", f"Made {pd.Timestamp.now(tz='Asia/Taipei'):%Y-%m-%d %H:%M} Taipei by `python -m src.expectation_retest run`. Registered in TRACK 3.160 before the first run. "
         f"{len(T):,} company-sessions with a scored item ({T.ticker.nunique()} companies, {T.day.min():%Y-%m-%d} to {T.day.max():%Y-%m-%d}; {len(SC):,} scored items before one was kept per company and session). "
         f"'Before' and 'after' are the share's move minus the move of the chip fund {FUND}, in percentage points. The reader's score says what the item says; 'before' says what the share had already done.", "",
         f"## The centre cell: score limit {thr}, {k} sessions before, {lim:g}% before", "", "| what the item says (reader's score) | what the share did before | items | separate days | after 1 session | after 2 | after 3 | share with a rise after 1 |", "|---|---|---|---|---|---|---|---|"]
    for fa in ("bad", "neither", "good"):
        for be in ("already fell", "neither", "already rose"):
            m = (face == fa) & (bef == be); X = T[m]
            L.append(f"| {fa} | {be} | {len(X)} | {X.day.nunique()}{' (under ' + str(MIN_DAYS) + ')' if X.day.nunique() < MIN_DAYS else ''} | " + (" | ".join(f"{X[f'post{q}'].mean():+.2f}" for q in HOR) + f" | {(X.post1 > 0).mean() * 100:.0f}% |" if len(X) else " | | | |"))
    ga, za, a1, a0, gb, zb, b1, b0 = G[CENTRE]
    L += ["", "## The founder's two statements", "", "| statement | at the centre cell | cells of the 81 with 20 items on each side | the whole grid against 2,000 random mixes |", "|---|---|---|---|",
          f"| RELIEF: bad news after a fall reacts better than bad news without one | {'%+.2f points' % ga if np.isfinite(ga) else 'too few items'} ({a1} items after a fall, {a0} without) | {na} | a grid this strong or stronger in {pa:.1f}% of the mixes: {'PASSES' if pa < 5 and na else 'does not pass'} |",
          f"| SELL THE NEWS: good news after a rise reacts worse than good news without one | {'%+.2f points' % gb if np.isfinite(gb) else 'too few items'} ({b1} items after a rise, {b0} without) | {nb} | a grid this strong or stronger in {pb:.1f}% of the mixes: {'PASSES' if pb < 5 and nb else 'does not pass'} |",
          "", "A positive number supports the statement. Limits: items of different companies on one day are counted as separate (the column of separate days shows how many days stand behind a line); 'before' is a price measure of expectation, "
          "not a reading of what was expected; the scores are the reader's, made without knowledge of the price.", "", "## Every cell, 1 session after (points; blank = fewer than 20 items on a side)", "",
          "| score limit | sessions before | move before % | RELIEF gap | items after a fall / without | SELL THE NEWS gap | items after a rise / without |", "|---|---|---|---|---|---|---|"]
    for (c_thr, c_k, c_lim, c_h), v in G.items():
        if c_h == 1: L.append(f"| {c_thr} | {c_k} | {c_lim:g} | {'%+.2f' % v[0] if np.isfinite(v[0]) else ''} | {v[2]} / {v[3]} | {'%+.2f' % v[4] if np.isfinite(v[4]) else ''} | {v[6]} / {v[7]} |")
    DOC.parent.mkdir(exist_ok=True); DOC.write_text("\n".join(L) + "\n")
    OUTJ.write_text(json.dumps(dict(items=len(T), companies=int(T.ticker.nunique()), relief=dict(centre_gap=None if not np.isfinite(ga) else round(float(ga), 3), cells=int(na), mixes_pct=round(float(pa), 2)),
                                    sell_the_news=dict(centre_gap=None if not np.isfinite(gb) else round(float(gb), 3), cells=int(nb), mixes_pct=round(float(pb), 2)), draws=DRAWS, seed=SEED), indent=1))
    print(f"J24, news against what was already in the price: {len(T):,} company-sessions of {T.ticker.nunique()} companies, {T.day.min():%Y} to {T.day.max():%Y}.")
    print(f"  RELIEF (bad news after a fall reacts better): centre {'%+.2f points' % ga if np.isfinite(ga) else 'too few items'} ({a1} against {a0} items); whole grid as strong in {pa:.1f}% of {DRAWS:,} mixes -> {'PASSES' if pa < 5 and na else 'does not pass'}")
    print(f"  SELL THE NEWS (good news after a rise reacts worse): centre {'%+.2f points' % gb if np.isfinite(gb) else 'too few items'} ({b1} against {b0} items); whole grid as strong in {pb:.1f}% of {DRAWS:,} mixes -> {'PASSES' if pb < 5 and nb else 'does not pass'}")
    print(f"-> {DOC}, {OUTJ} (took {time.time() - t0:.0f} seconds)")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("cmd", choices=["run"]); ap.parse_args(); cmd_run()
