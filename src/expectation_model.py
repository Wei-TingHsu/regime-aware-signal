"""expectation_model.py -- E-1, version 1: does 'what the earlier news said' explain the reaction to a new item beyond what the item says?

The design is docs/EXPECTATION_MODEL.md (TRACK 3.161; the details fixed before the first run are in TRACK 3.163). Founder, 23 Dec 2026: 'a rigorous
piece of ML design rather than simple time session differ'.

For every scored item i (the reader's score a_i, from -1 to +1) of a company:
    earlier items j = the scored items of the same thread whose reaction session came BEFORE item i's, within D days
    weight          w_j = 0.5 ^ (age of j in days / H)                      H = the half-life
    expectation     E_i = sum(w_j x a_j) / sum(w_j)                          what the earlier news said
    blur            U_i = square root of sum(w_j x (a_j - E_i)^2) / sum(w_j) how far the earlier items disagree
    surprise        S_i = a_i - E_i
    price before    P_i = the share minus the chip fund over the 5 sessions before the item, in points
    reaction        R_i = the share minus the chip fund from the last close before the item to the close 1, 2 or 3 sessions after
Thread, version 1: the same company; and, as a second run, the same company and the same kind of item.
Two models are fitted on the items of 2010 to 2019 only and judged on 2020 to 2026, which the fitting never sees:
    today's model   R = b0 + b1 a
    the new model   R = b0 + b1 a + b2 S + b3 P
'Gain' = by how many per cent the new model's average squared error on 2020 to 2026 is lower than today's (below zero = it predicts worse).
Only items with at least one earlier item are used, for both models. Grid, judged together: D = 10, 30, 90; H = D/3 and D; two threads; 1, 2, 3
sessions = 36 cells; a cell needs 200 items to fit and 300 to judge. Luck check: S and P are handed to other items 2,000 times (the same mix for
every cell), and the model passes only when its average gain over the grid is larger than in 95% of the mixes. Free; no model is asked.

    python -m src.expectation_model run        # -> docs/expectation_model.md, docs/expectation_model.json
"""
from __future__ import annotations
import argparse, json, time
from pathlib import Path
import numpy as np, pandas as pd

DAYS = [10, 30, 90]; HALF = ["D/3", "D"]; THREADS = ["company", "company and kind"]; HOR = [1, 2, 3]; CENTRE = (30, "D/3", "company", 1); SPLIT = pd.Timestamp("2020-01-01"); DRAWS = 2000; SEED = 20261224; MIN_FIT = 200; MIN_JUDGE = 300; FUND = "SMH"; PRE = 5
DOC = Path("docs/expectation_model.md"); OUTJ = Path("docs/expectation_model.json")


def _load():
    from src.selloff_study import _px
    from src.selloff_news_after import _naive_ny
    P = _px(); SC = []
    for f, kind in ((Path("processed/ai_earnings_scores.csv"), "results"), (Path("processed/ai_events_scores.csv"), "event")):
        if f.exists():
            a = pd.read_csv(f); a["accepted_ny"] = _naive_ny(a["accepted_ny"]); a["own_stock"] = pd.to_numeric(a.get("own_stock"), errors="coerce")
            a["kind"] = (kind + ": " + a["event_type"].astype(str).str.lower().str.strip()) if "event_type" in a.columns else kind; SC.append(a[["ticker", "accepted_ny", "own_stock", "kind"]].dropna())
    if not SC: raise SystemExit("no scored items on this disk (processed/ai_earnings_scores.csv, processed/ai_events_scores.csv)")
    if FUND not in P: raise SystemExit(f"no prices of {FUND} on this disk")
    return pd.concat(SC, ignore_index=True), P


def build(SC: pd.DataFrame, P: dict):
    """the table of items (one per company and reaction session, the strongest score) and, for each cell of the grid, the surprise of every item"""
    f = P[FUND].close; rows = []
    for tk, g in SC.groupby("ticker"):
        d = P.get(tk)
        if d is None: continue
        c = d.close.dropna(); ix = pd.DatetimeIndex(c.index); ix = (ix.tz_localize(None) if ix.tz is not None else ix).normalize(); fc = f.reindex(c.index).ffill().to_numpy(float); cv = c.to_numpy(float); closes = (ix + pd.Timedelta(hours=16)).values
        for r in g.itertuples():
            j = int(np.searchsorted(closes, pd.Timestamp(r.accepted_ny).to_datetime64(), side="right"))      # the first session that closes after the item
            if j < PRE + 1 or j + max(HOR) - 1 >= len(cv): continue
            row = dict(ticker=tk, j=j, day=ix[j], a=float(r.own_stock), kind=str(r.kind), P=((cv[j - 1] / cv[j - 1 - PRE] - 1) - (fc[j - 1] / fc[j - 1 - PRE] - 1)) * 100)
            for h in HOR: row[f"R{h}"] = ((cv[j + h - 1] / cv[j - 1] - 1) - (fc[j + h - 1] / fc[j - 1] - 1)) * 100
            rows.append(row)
    A = pd.DataFrame(rows).replace([np.inf, -np.inf], np.nan).dropna()
    if A.empty: raise SystemExit("no scored item could be joined to prices")
    T = A.loc[A.assign(x=A.a.abs()).sort_values("x", ascending=False).drop_duplicates(["ticker", "j"]).index].sort_values(["ticker", "j"]).reset_index(drop=True)
    S = {(D, hm, th): np.full(len(T), np.nan) for D in DAYS for hm in HALF for th in THREADS}; U = np.full(len(T), np.nan); N = np.zeros(len(T), int)
    for tk, g in T.groupby("ticker"):
        idx = g.index.to_numpy(); day = g.day.to_numpy(); a = g.a.to_numpy(); kind = g.kind.to_numpy()
        for n, i in enumerate(idx):
            age = (day[n] - day[:n]).astype("timedelta64[D]").astype(float)      # earlier reaction sessions of this company only
            for D in DAYS:
                near = age <= D
                for th in THREADS:
                    m = near & (kind[:n] == kind[n]) if th == "company and kind" else near
                    if not m.any(): continue
                    for hm in HALF:
                        w = 0.5 ** (age[m] / (D / 3.0 if hm == "D/3" else float(D))); E = float((w * a[:n][m]).sum() / w.sum()); S[(D, hm, th)][i] = a[n] - E
                        if (D, hm, th) == CENTRE[:3]: U[i] = float(np.sqrt((w * (a[:n][m] - E) ** 2).sum() / w.sum())); N[i] = int(m.sum())
    return T, S, U, N


def _mse(Xf, yf, Xj, yj):
    b = np.linalg.lstsq(Xf, yf, rcond=None)[0]; return float(((yj - Xj @ b) ** 2).mean()), b


def gain(a, s, p, y, fit, cols=("S", "P")):
    """(gain in per cent, items fitted, items judged, the new model's coefficients) for one cell; None when the cell is too small"""
    ok = np.isfinite(s) & np.isfinite(p); f = ok & fit; g = ok & ~fit
    if f.sum() < MIN_FIT or g.sum() < MIN_JUDGE: return None
    one = np.ones(len(a)); X0 = np.column_stack([one, a]); X1 = np.column_stack([one, a] + ([s] if "S" in cols else []) + ([p] if "P" in cols else []))
    m0, _b = _mse(X0[f], y[f], X0[g], y[g]); m1, b1 = _mse(X1[f], y[f], X1[g], y[g]); return (1 - m1 / m0) * 100, int(f.sum()), int(g.sum()), b1


def cmd_run():
    t0 = time.time(); SC, P = _load(); T, S, U, N = build(SC, P); a = T.a.to_numpy(); p = T.P.to_numpy(); fit = (T.day < SPLIT).to_numpy(); rng = np.random.default_rng(SEED)
    cells = [(D, hm, th, h) for D in DAYS for hm in HALF for th in THREADS for h in HOR]; Y = {h: T[f"R{h}"].to_numpy() for h in HOR}
    G = {c: gain(a, S[c[:3]], p, Y[c[3]], fit) for c in cells}; live = [c for c in cells if G[c] is not None]
    if not live: raise SystemExit(f"no cell of the grid has {MIN_FIT} items to fit and {MIN_JUDGE} to judge: {int(fit.sum())} items before 2020, {int((~fit).sum())} from 2020; items with an earlier item at the centre: {int(np.isfinite(S[CENTRE[:3]]).sum())}")
    obs = float(np.mean([G[c][0] for c in live])); cnt = 0
    for _ in range(DRAWS):
        o = rng.permutation(len(T)); v = [x[0] for x in (gain(a, S[c[:3]][o], p[o], Y[c[3]], fit) for c in live) if x is not None]
        cnt += bool(v) and float(np.mean(v)) >= obs
    share = cnt / DRAWS * 100; ok = share < 5 and obs > 0; C = G.get(CENTRE); sc = S[CENTRE[:3]]; yc = Y[CENTRE[3]]
    onlyS = gain(a, sc, p, yc, fit, cols=("S",)); onlyP = gain(a, sc, p, yc, fit, cols=("P",)); have = np.isfinite(sc)
    L = ["# E-1, version 1: news against what the earlier news said", "", f"Made {pd.Timestamp.now(tz='Asia/Taipei'):%Y-%m-%d %H:%M} Taipei by `python -m src.expectation_model run`. Design: `docs/EXPECTATION_MODEL.md` (TRACK 3.161, 3.163), fixed before the first run. "
         f"{len(T):,} items (one per company and reaction session; {T.ticker.nunique()} companies, {T.day.min():%Y-%m-%d} to {T.day.max():%Y-%m-%d}); {int(fit.sum()):,} before 2020 for fitting, {int((~fit).sum()):,} from 2020 for judging. "
         f"At the centre ({CENTRE[0]} days, half-life {CENTRE[0] // 3} days, thread = the company, 1 session) {int(have.sum()):,} items have at least one earlier item; the middle item has {int(np.median(N[have])) if have.any() else 0} earlier items and a blur of {np.nanmedian(U):.2f}.", "",
         "## The verdict", "", f"Average gain over the {len(live)} cells that are large enough: **{obs:+.2f}%** of today's squared error on 2020 to 2026. A grid this good or better in **{share:.1f}%** of {DRAWS:,} random mixes: **{'PASSES' if ok else 'does not pass'}** (limit 5%, and the gain must be above zero).", ""]
    if C:
        b = C[3]; L += ["## The centre cell", "", f"Fitted on {C[1]:,} items before 2020: reaction = {b[0]:+.3f} {b[1]:+.3f} x score {b[2]:+.3f} x surprise {b[3]:+.3f} x price before. Judged on {C[2]:,} items from 2020: gain {C[0]:+.2f}%.", "",
                "| what the number means | value |", "|---|---|", f"| b1: points of reaction for a score of +1 with no surprise and no move before | {b[1]:+.2f} |", f"| b2: extra points for a surprise of +1 (the item says more than the earlier news did) | {b[2]:+.2f} |",
                f"| b3: points for each point the share had already gained on the fund in the {PRE} sessions before | {b[3]:+.3f} |", f"| gain with the surprise alone (no price term) | {'%+.2f%%' % onlyS[0] if onlyS else 'too few items'} |", f"| gain with the price term alone (no surprise) | {'%+.2f%%' % onlyP[0] if onlyP else 'too few items'} |"]
    L += ["", "## Every cell", "", "| days D | half-life | thread | sessions after | items fitted | items judged | gain % | b2 surprise | b3 price before |", "|---|---|---|---|---|---|---|---|---|"]
    for c in cells:
        g = G[c]; L.append(f"| {c[0]} | {c[0] // 3 if c[1] == 'D/3' else c[0]} | {c[2]} | {c[3]} | " + (f"{g[1]} | {g[2]} | {g[0]:+.2f} | {g[3][2]:+.2f} | {g[3][3]:+.3f} |" if g else "too few | too few | | | |"))
    L += ["", "Limits: a thread here is only 'the same company' or 'the same company and kind of item', so two unrelated matters of one company fall into one thread; the scores are the reader's; items of several companies on one day are counted as separate. "
          "Version 2 has the reader name the thread, its stage and what is expected next."]
    DOC.parent.mkdir(exist_ok=True); DOC.write_text("\n".join(L) + "\n")
    OUTJ.write_text(json.dumps(dict(items=len(T), fitted=int(fit.sum()), judged=int((~fit).sum()), cells=len(live), mean_gain_pct=round(obs, 3), mixes_pct=round(share, 2), passes=bool(ok), centre=None if not C else dict(gain_pct=round(C[0], 3), b=[round(float(x), 4) for x in C[3]]), draws=DRAWS, seed=SEED), indent=1))
    print(f"E-1, version 1: {len(T):,} items of {T.ticker.nunique()} companies; fitted on {int(fit.sum()):,} before 2020, judged on {int((~fit).sum()):,} from 2020; {len(live)} of {len(cells)} cells large enough.")
    print(f"  average gain over the grid: {obs:+.2f}% of today's squared error; as good or better in {share:.1f}% of {DRAWS:,} mixes -> {'PASSES' if ok else 'does not pass'}")
    if C: print(f"  centre: reaction = {C[3][0]:+.3f} {C[3][1]:+.3f} x score {C[3][2]:+.3f} x surprise {C[3][3]:+.3f} x price before; gain {C[0]:+.2f}%" + (f"; surprise alone {onlyS[0]:+.2f}%" if onlyS else "") + (f"; price term alone {onlyP[0]:+.2f}%" if onlyP else ""))
    print(f"-> {DOC}, {OUTJ} (took {time.time() - t0:.0f} seconds)")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("cmd", choices=["run"]); ap.parse_args(); cmd_run()
