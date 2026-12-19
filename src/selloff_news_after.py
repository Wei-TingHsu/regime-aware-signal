"""selloff_news_after.py -- retest J1 of docs/CONNECTED_RETESTS.md: the sell-off rules and the news that arrives AFTER the fall.

Founder, 5 Dec 2026: 'the correct way of thinking this is by making sure that the next day after sell off 5% does not have any bounce back news
coming in, and if there are no bouncing news affecting the situation, how will the stocks react on that next day.' Every sell-off test so far
used only what was known at the close of the fall day (TRACK 3.92 to 3.106). This script marks, for every past trade of the frozen rules
SS-2a, SS-2b, SS-2c, what arrived between the close of the fall day and the exit, and prints the result of the trades class by class.

    python -m src.selloff_news_after run        # free, no download; reads only files already on this disk

What counts (registered in TRACK 3.157 before the first run):
  A  own good news      a scored item of the company itself with an own-stock score of +0.3 or more        (13 scored AI-chain companies)
  B  own bad news       the same with -0.3 or less
  U  own filing, direction not read     an 8-K of the company in the window that carries no score          (the other companies, and years before the scores)
  C  group news         a peer's results read as positive (score +0.3 or more)        [dated news]
                        the sector fund up 2% or more on a day in the window          [price move, shown apart]
  D  market-wide        a Fed statement day or a large data release in the window     [dated news]
                        the S&P 500 up 1.5% or more on a day in the window            [price move, shown apart]
  E  nothing dated on file
The three limits (0.3, 2%, 1.5%) are run at three values each (27 combinations). A class built from a PRICE move is not a cause: it shows how
much of a loss was the group's or the market's own rebound. Classes A to E are known only after the trade; they explain, they cannot select.
The forms that can be traded (F1 skip scheduled news, F2 the news before the open, F3 leave on the first rebound day, F4 size by the number
of peers that fell) are printed in the second half. Cost: 30 basis points a trade, the figure of test SO-T (TRACK 3.103); the founder's
real-cost function is not reused here, so the totals differ a little from docs/selloff_real.md.
"""
from __future__ import annotations
import argparse, json
from pathlib import Path
import numpy as np, pandas as pd

COST_BP = 30.0; THR = [0.2, 0.3, 0.5]; GRP = [1.5, 2.0, 3.0]; MKT = [1.0, 1.5, 2.0]; CENTRE = (0.3, 2.0, 1.5)
BIG = ("cpi", "consumer price", "pce", "payroll", "employment situation", "gdp"); CODES = ("SS-2a", "SS-2b", "SS-2c")
DRAWS = 2000; SEED = 20261219; MIN_DAYS = 30; SPLIT = pd.Timestamp("2018-01-01")
OUT = Path("docs/selloff_news_after.md"); OUTJ = Path("docs/selloff_news_after.json")


def _naive_ny(s: pd.Series) -> pd.Series:
    s = pd.to_datetime(s, errors="coerce")
    try:
        if s.dt.tz is not None: s = s.dt.tz_convert("America/New_York").dt.tz_localize(None)
    except (AttributeError, TypeError): pass
    return s


def _load():
    """the trades of the three frozen rules, rebuilt exactly as `python -m src.selloff_rules risk` rebuilds them, and every dated item on this disk"""
    from src import selloff_search as S
    from src.selloff_study import ROOT, _px, _stocks, CHAIN
    from src.selloff_rules import apply_condition, OUT as RULES, GROUP
    from src import selloff_inputs as SI
    if not RULES.exists(): raise SystemExit("docs/selloff_rules.json is missing: run `python -m src.selloff_rules freeze` first")
    R = [r for r in json.loads(RULES.read_text())["rules"] if r["code"] in CODES]; E = pd.read_csv(ROOT / "events.csv", parse_dates=["day"]); E["event_id"] = E.index; P = _px(); unit, dfn = S.BASES[GROUP]
    B = E[(E.unit == unit) & (E.definition == dfn)].sort_values("day").reset_index(drop=True)
    tabs = {tn: pd.read_csv(S.TB / f"{tn}.csv").drop_duplicates("event_id").set_index("event_id").reindex(B.event_id.to_numpy()) for tn in S.TABLES if (S.TB / f"{tn}.csv").exists()}
    rows = []
    for r in R:
        m = np.logical_and.reduce([apply_condition(c, tabs[c["table"]]) for c in r["conditions"]]); h = int(r["exit"])
        for q in np.flatnonzero(m):
            b = B.iloc[q]; d = P.get(b.ticker); i = int(b.i)
            if d is None or i + h >= len(d) or i < 1: continue
            rows.append(dict(rule=r["code"], ticker=str(b.ticker), day=pd.Timestamp(b.day), i=i, h=h))
    T = pd.DataFrame(rows)
    F8 = pd.read_csv(ROOT / "filings8k.csv") if (ROOT / "filings8k.csv").exists() else pd.DataFrame(columns=["ticker", "accepted_ny", "results"])
    F8["accepted_ny"] = _naive_ny(F8["accepted_ny"]); F8["results"] = F8["results"].astype(str).str.lower().isin(["true", "1", "1.0"]); F8 = F8.dropna(subset=["accepted_ny"])
    pe, pv = Path("processed/ai_earnings_scores.csv"), Path("processed/ai_events_scores.csv"); SC = []
    for f, kind in ((pe, "results"), (pv, "event")):
        if f.exists():
            a = pd.read_csv(f); a["accepted_ny"] = _naive_ny(a["accepted_ny"]); a["own_stock"] = pd.to_numeric(a.get("own_stock"), errors="coerce"); a["kind"] = kind
            SC.append(a[["ticker", "accepted_ny", "own_stock", "kind"]].dropna())
    SC = pd.concat(SC, ignore_index=True) if SC else pd.DataFrame(columns=["ticker", "accepted_ny", "own_stock", "kind"])
    dr = Path("data_provenance/doc_reads"); fed = sorted({pd.Timestamp(p.name.split("__")[1][:8]) for p in dr.glob("fomc_statement__*") if p.name.split("__")[1][:8].isdigit()}) if dr.exists() else []
    rel = []
    if Path("processed/prints.csv").exists():
        pr = pd.read_csv("processed/prints.csv"); nm = pr["name"].astype(str).str.lower() + " " + pr.get("series", pd.Series("", index=pr.index)).astype(str).str.lower()
        rel = sorted(set(pd.to_datetime(pr["date"], errors="coerce")[nm.apply(lambda x: any(w in x for w in BIG))].dropna().dt.normalize()))
    comp = pd.read_csv(SI.SEC / "companies.csv", dtype=str) if (SI.SEC / "companies.csv").exists() else pd.DataFrame(columns=["ticker", "sic"])
    sec = dict(zip(comp.ticker, comp.sic.map(SI.sector_of))) if len(comp) else {}
    stocks = [t for t in _stocks() if t in P]; groups = {}
    for t in stocks: groups.setdefault(sec.get(t, "other"), []).append(t)
    chain = [t for t in CHAIN if t in P]
    def peers(t): return [p for p in (chain if t in chain else groups.get(sec.get(t, "other"), [])) if p != t]
    def fund(t): return "SMH" if (t in chain and "SMH" in P) else SI.SECTOR_FUND.get(sec.get(t, "other"), "SPY") if SI.SECTOR_FUND.get(sec.get(t, "other"), "SPY") in P else "SPY"
    return T, P, F8, SC, fed, rel, peers, fund


def mark(T, P, F8, SC, fed, rel, peers, fund) -> pd.DataFrame:
    """one row per trade with its result and everything dated that arrived between the close of the fall day and the exit"""
    f8 = {t: g.sort_values("accepted_ny") for t, g in F8.groupby("ticker")}; sc = {t: g.sort_values("accepted_ny") for t, g in SC.groupby("ticker")}
    first_score = {t: g.accepted_ny.min() for t, g in sc.items()}; fedset = set(fed); relset = set(rel); spy = P["SPY"]; out = []
    for r in T.itertuples():
        d = P[r.ticker]; i, h = r.i, r.h; days = d.index[i + 1:i + h + 1]; t0 = d.index[i] + pd.Timedelta(hours=16); t1 = days[0] + pd.Timedelta(hours=9, minutes=30); tx = days[-1] + pd.Timedelta(hours=16)
        ent = float(d.open.iloc[i + 1]); sret = float(d.close.iloc[i + h]) / ent - 1
        if days[0] not in spy.index or days[-1] not in spy.index: continue
        mret = float(spy.close.loc[days[-1]]) / float(spy.open.loc[days[0]]) - 1
        row = dict(rule=r.rule, ticker=r.ticker, day=r.day, entry=days[0], exit=days[-1], alone_bp=-sret * 1e4 - COST_BP, vs_bp=(-sret + mret) * 1e4 - COST_BP)
        own = f8.get(r.ticker); own = own[(own.accepted_ny > t0) & (own.accepted_ny <= tx)] if own is not None else None
        s = sc.get(r.ticker); s = s[(s.accepted_ny > t0) & (s.accepted_ny <= tx)] if s is not None else None
        covered = r.ticker in first_score and first_score[r.ticker] <= t0
        row.update(own_filing=bool(own is not None and len(own)), own_results=bool(own is not None and own.results.any()), covered=bool(covered),
                   own_max=float(s.own_stock.max()) if s is not None and len(s) else np.nan, own_min=float(s.own_stock.min()) if s is not None and len(s) else np.nan,
                   night_filing=bool(own is not None and (own.accepted_ny <= t1).any()), night_max=np.nan, night_min=np.nan)
        if s is not None and len(s) and (s.accepted_ny <= t1).any(): n = s[s.accepted_ny <= t1]; row["night_max"] = float(n.own_stock.max()); row["night_min"] = float(n.own_stock.min())
        pmax = np.nan; presults = False
        for p in peers(r.ticker):
            g = f8.get(p)
            if g is not None and ((g.accepted_ny > t0) & (g.accepted_ny <= tx) & g.results).any(): presults = True
            q = sc.get(p)
            if q is not None:
                q = q[(q.accepted_ny > t0) & (q.accepted_ny <= tx) & (q.kind == "results")]
                if len(q): pmax = float(np.nanmax([pmax, q.own_stock.max()])) if np.isfinite(pmax) else float(q.own_stock.max())
        row.update(peer_results=presults, peer_max=pmax, fed_day=bool(any(x in fedset for x in days)), release_day=bool(any(x in relset for x in days)))
        fc = P[fund(r.ticker)].close; fr = fc.pct_change().reindex(days).to_numpy(float) * 100; mr = spy.close.pct_change().reindex(days).to_numpy(float) * 100
        row.update(fund_max=float(np.nanmax(fr)) if np.isfinite(fr).any() else np.nan, spx_max=float(np.nanmax(mr)) if np.isfinite(mr).any() else np.nan)
        cl = d.close.iloc[i + 1:i + h + 1].to_numpy(float)                                # F3: leave at the close of the first rebound day
        for g_ in GRP:
            k = next((j for j in range(len(days)) if (np.isfinite(fr[j]) and fr[j] >= g_)), None); row[f"stop_fund_{g_}"] = (-(cl[k] / ent - 1) * 1e4 - COST_BP) if k is not None else row["alone_bp"]
        for th in THR:
            k = None
            for j, dd in enumerate(days):
                lo = (d.index[i + j] + pd.Timedelta(hours=16)); hi = dd + pd.Timedelta(hours=16); hit = dd in fedset
                if s is not None and len(s) and ((s.accepted_ny > lo) & (s.accepted_ny <= hi) & (s.own_stock >= th)).any(): hit = True
                if hit: k = j; break
            row[f"stop_news_{th}"] = (-(cl[k] / ent - 1) * 1e4 - COST_BP) if k is not None else row["alone_bp"]
        nd = 0
        for p in peers(r.ticker):
            c = P[p].close
            if r.day in c.index:
                j = c.index.get_loc(r.day)
                if j > 0 and float(c.iloc[j]) / float(c.iloc[j - 1]) - 1 <= -0.03: nd += 1
        row["peers_down"] = nd; out.append(row)
    return pd.DataFrame(out)


def flags(M: pd.DataFrame, thr: float, g: float, m: float) -> pd.DataFrame:
    A = (M.own_max >= thr).fillna(False).to_numpy(); Bn = (M.own_min <= -thr).fillna(False).to_numpy(); U = M.own_filing.to_numpy() & ~A & ~Bn
    Cn = (M.peer_max >= thr).fillna(False).to_numpy(); Dn = (M.fed_day | M.release_day).to_numpy(); Cp = (M.fund_max >= g).fillna(False).to_numpy(); Dp = (M.spx_max >= m).fillna(False).to_numpy()
    return pd.DataFrame(dict(A=A, B=Bn, U=U, Cn=Cn, Dn=Dn, Cp=Cp, Dp=Dp, bounce_news=A | Cn | Dn, bounce_price=Cp | Dp), index=M.index)


def _line(M: pd.DataFrame, k: np.ndarray) -> dict:
    s = M[k]
    if not len(s): return dict(trades=0, days=0, vs=np.nan, vs_new=np.nan, alone=np.nan, gain=np.nan)
    new = s[s.day >= SPLIT]
    return dict(trades=int(len(s)), days=int(s.day.nunique()), vs=float(s.vs_bp.mean()), vs_new=float(new.vs_bp.mean()) if len(new) else np.nan, alone=float(s.alone_bp.mean()), gain=float((s.vs_bp > 0).mean()))


def _z(y: np.ndarray, b: np.ndarray) -> float:
    """how far apart the two groups' averages are, in units of their own noise (positive = the trades WITHOUT the news did better)"""
    a, c = y[~b], y[b]
    if len(a) < 5 or len(c) < 5: return np.nan
    se = np.sqrt(a.var(ddof=1) / len(a) + c.var(ddof=1) / len(c)); return float((a.mean() - c.mean()) / se) if se > 0 else np.nan


def analyse(M: pd.DataFrame, draws: int = DRAWS, seed: int = SEED) -> tuple:
    rng = np.random.default_rng(seed); L = []; J = {}; P_ = print
    def bp(v): return f"{v:+.0f}" if np.isfinite(v) else ""
    def fmt(x): return f"{x['trades']} | {x['days']} | {bp(x['vs'])} | {bp(x['vs_new'])} | {bp(x['alone'])} | {x['gain']:.0%}" if x["trades"] else "0 | 0 | | | |"
    for code in [c for c in CODES if (M.rule == c).any()]:
        S = M[M.rule == code].reset_index(drop=True); F = flags(S, *CENTRE); y = S.vs_bp.to_numpy(float); J[code] = {}
        L += ["", f"## {code}: {len(S)} trades on {S.day.nunique()} separate days, {S.day.min():%Y} to {S.day.max():%Y}", "",
              f"All trades: {y.mean():+.0f} bp a trade against the S&P 500 after {COST_BP:.0f} bp of cost; {S.alone_bp.mean():+.0f} bp alone. Scored companies (direction of the news known): {int(S.covered.sum())} of {len(S)} trades.", "",
              "### What arrived between the close of the fall day and the exit (dated news; limits +0.3)", "",
              "| class | trades | separate days | against the S&P 500, bp | the same, 2018 on | the stock alone, bp | share with a gain |", "|---|---|---|---|---|---|---|"]
        own_only = F.B.to_numpy() & ~F.bounce_news.to_numpy(); unread = F.U.to_numpy() & ~F.bounce_news.to_numpy() & ~own_only; nothing = ~F.bounce_news.to_numpy() & ~own_only & ~unread
        cls = [("A. own good news", F.A.to_numpy()), ("C. a peer's results read as good, none of its own", F.Cn.to_numpy() & ~F.A.to_numpy()), ("D. Fed statement or large release in the window, neither of the above", F.Dn.to_numpy() & ~F.A.to_numpy() & ~F.Cn.to_numpy()),
               ("**any dated bounce-back news (A, C or D)**", F.bounce_news.to_numpy()), ("B. own bad news only", own_only), ("U. own filing, direction not read", unread), ("**E. nothing dated on file**", nothing),
               ("no positive item at all (B, U and E together)", ~F.bounce_news.to_numpy())]
        for name, k in cls:
            x = _line(S, k); L.append(f"| {name} | {fmt(x)} |"); J[code][name.strip("*")] = x
        e = _line(S, nothing); nb = _line(S, ~F.bounce_news.to_numpy()); bb = _line(S, F.bounce_news.to_numpy()); loss = np.minimum(y, 0); tot = loss.sum()
        share = float(loss[F.bounce_news.to_numpy()].sum() / tot) if tot < 0 else np.nan; share_p = float(loss[F.bounce_price.to_numpy()].sum() / tot) if tot < 0 else np.nan
        L += ["", f"Share of the rule's total losses that sits in trades with dated bounce-back news: {share:.0%} (those trades are {F.bounce_news.mean():.0%} of all trades). In trades where the sector fund or the S&P 500 had a strong up day: {share_p:.0%} ({F.bounce_price.mean():.0%} of all trades).", "",
              "### Price moves in the window (not a cause: how much of the result was the group's or the market's own rebound)", "", "| class | trades | separate days | against the S&P 500, bp | the same, 2018 on | the stock alone, bp | share with a gain |", "|---|---|---|---|---|---|---|"]
        for name, k in [(f"sector fund up {CENTRE[1]:g}% or more on a day", F.Cp.to_numpy()), ("sector fund not", ~F.Cp.to_numpy()), (f"S&P 500 up {CENTRE[2]:g}% or more on a day", F.Dp.to_numpy()), ("S&P 500 not", ~F.Dp.to_numpy()), ("**no dated news and no strong up day**", ~F.bounce_news.to_numpy() & ~F.bounce_price.to_numpy())]:
            x = _line(S, k); L.append(f"| {name} | {fmt(x)} |"); J[code][name.strip("*")] = x
        # chance: is the gap between 'no dated bounce-back news' and 'with' larger than labels mixed at random give? One verdict for the 3 limits of the score (the grid of dated news)
        cells = [flags(S, th, CENTRE[1], CENTRE[2]).bounce_news.to_numpy() for th in THR]; obs = [_z(y, b) for b in cells]; best = np.nanmax(np.abs(obs)) if np.isfinite(obs).any() else np.nan; hit = 0; n_ok = 0
        if np.isfinite(best):
            for _ in range(draws):
                yy = rng.permutation(y); zz = [_z(yy, b) for b in cells]
                if np.isfinite(zz).any(): n_ok += 1; hit += np.nanmax(np.abs(zz)) >= best
        p = (hit + 1) / (n_ok + 1) if n_ok else np.nan; zc = obs[THR.index(CENTRE[0])]
        enough = nb["days"] >= MIN_DAYS and bb["days"] >= MIN_DAYS
        L += ["", f"**Chance.** Gap at the centre limit: trades without dated bounce-back news {nb['vs']:+.0f} bp, with {bb['vs']:+.0f} bp. Labels mixed at random among this rule's own trades {draws} times, the three score limits judged together: a gap this large or larger in {p:.1%} of the mixes."
              + ("" if enough else f" One side has under {MIN_DAYS} separate days ({nb['days']} and {bb['days']}): a description, not a result.")]
        J[code]["chance"] = dict(gap_z=zc, share_of_mixes=p, enough_days=bool(enough), losses_in_bounce_news=share, losses_in_strong_up_days=share_p)
        L += ["", "### The 27 combinations of the three limits: the trades with no dated bounce-back news and no strong up day", "", "| score limit | sector fund limit % | S&P 500 limit % | trades | separate days | against the S&P 500, bp | share with a gain |", "|---|---|---|---|---|---|---|"]
        for th in THR:
            for g in GRP:
                for m in MKT:
                    f = flags(S, th, g, m); x = _line(S, ~f.bounce_news.to_numpy() & ~f.bounce_price.to_numpy()); L.append(f"| {th} | {g:g} | {m:g} | {x['trades']} | {x['days']} | " + (f"{x['vs']:+.0f} | {x['gain']:.0%} |" if x["trades"] else " | |"))
        # the forms that can be traded
        sched = (S.own_results | S.peer_results | S.fed_day | S.release_day).to_numpy(); nf = S.night_filing.to_numpy(); npos = (S.night_max >= CENTRE[0]).fillna(False).to_numpy(); nneg = (S.night_min <= -CENTRE[0]).fillna(False).to_numpy()
        L += ["", "### The forms that can be traded (each uses only what is known in time)", "", "| form | group | trades | separate days | against the S&P 500, bp | the same, 2018 on | the stock alone, bp | share with a gain |", "|---|---|---|---|---|---|---|---|"]
        forms = [("F1 skip scheduled news", "no results of its own or of a peer, no Fed day, no large release in the window (the trades kept)", ~sched), ("F1", "one of them in the window (the trades skipped)", sched),
                 ("F2 the news before the open", "no filing of its own between the close and the next open", ~nf), ("F2", "a filing of its own overnight, read as good", npos), ("F2", "a filing of its own overnight, read as bad", nneg & ~npos), ("F2", "a filing of its own overnight, direction not read", nf & ~npos & ~nneg),
                 ("F4 peers that fell 3% or more on the fall day", "none", (S.peers_down == 0).to_numpy()), ("F4", "one or two", ((S.peers_down >= 1) & (S.peers_down <= 2)).to_numpy()), ("F4", "three or more", (S.peers_down >= 3).to_numpy())]
        for a, b, k in forms:
            x = _line(S, k); L.append(f"| {a} | {b} | {fmt(x)} |"); J[code][f"{a}: {b}"] = x
        L += ["", "F3, leave at the close of the first rebound day (the stock alone, bp a trade; every trade counted, a trade with no such day keeps its normal exit):", "", "| exit rule | all trades | 2018 on |", "|---|---|---|", f"| the rule's own exit | {S.alone_bp.mean():+.0f} | {S[S.day >= SPLIT].alone_bp.mean():+.0f} |"]
        for th in THR: L.append(f"| leave on the first day with a good item of its own (score {th} or more) or a Fed statement | {S[f'stop_news_{th}'].mean():+.0f} | {S[S.day >= SPLIT][f'stop_news_{th}'].mean():+.0f} |")
        for g in GRP: L.append(f"| leave on the first day the sector fund closes {g:g}% or more up | {S[f'stop_fund_{g}'].mean():+.0f} | {S[S.day >= SPLIT][f'stop_fund_{g}'].mean():+.0f} |")
        J[code]["F3"] = {**{f"news_{th}": float(S[f"stop_news_{th}"].mean()) for th in THR}, **{f"fund_{g}": float(S[f"stop_fund_{g}"].mean()) for g in GRP}, "own_exit": float(S.alone_bp.mean())}
        P_(f"  {code}: {len(S)} trades, {S.day.nunique()} days | all {y.mean():+.0f} bp against the S&P 500 | E nothing dated on file: {e['trades']} trades, {e['days']} days, {e['vs']:+.0f} bp, gain {e['gain']:.0%}" if e["trades"] else f"  {code}: {len(S)} trades | E nothing dated on file: 0 trades")
        P_(f"         with dated bounce-back news: {bb['trades']} trades, {bb['vs']:+.0f} bp | without: {nb['trades']} trades, {nb['vs']:+.0f} bp | a gap this large in {p:.1%} of random mixes{'' if enough else ' (under ' + str(MIN_DAYS) + ' days on one side: description only)'}")
        P_(f"         losses sitting in trades with dated bounce-back news: {share:.0%} ({F.bounce_news.mean():.0%} of trades) | with a strong up day of the fund or the index: {share_p:.0%} ({F.bounce_price.mean():.0%} of trades)")
        P_(f"         F1 kept (nothing scheduled in the window): {_line(S, ~sched)['trades']} trades, {_line(S, ~sched)['vs']:+.0f} bp | skipped: {_line(S, sched)['trades']} trades, {_line(S, sched)['vs']:+.0f} bp")
        P_(f"         F3 alone: own exit {S.alone_bp.mean():+.0f} bp | leave on first good-news day {S[f'stop_news_{CENTRE[0]}'].mean():+.0f} | leave on first day the fund is up {CENTRE[1]:g}%: {S[f'stop_fund_{CENTRE[1]}'].mean():+.0f}")
    return L, J


def cmd_run():
    T, P, F8, SC, fed, rel, peers, fund = _load()
    if not len(T): raise SystemExit("no trades rebuilt: check docs/selloff_rules.json and data_provenance/selloff/")
    print(f"J1, news after the fall. Trades rebuilt: {len(T)} ({', '.join(f'{c} {int((T.rule == c).sum())}' for c in CODES)}). Dated items on this disk: {len(F8)} 8-K filings of {F8.ticker.nunique()} companies to {F8.accepted_ny.max():%Y-%m-%d}; "
          f"{len(SC)} scored items of {SC.ticker.nunique()} companies to {(SC.accepted_ny.max() if len(SC) else pd.NaT):%Y-%m-%d}; {len(fed)} Fed statement days; {len(rel)} large release days.")
    if not len(SC): print("  NOTE: the score files (processed/ai_earnings_scores.csv, ai_events_scores.csv) were not found: classes A, B and C cannot be told; only filings, Fed days and price moves are used.")
    M = mark(T, P, F8, SC, fed, rel, peers, fund); L, J = analyse(M)
    head = ["# J1: the sell-off rules and the news that arrived after the fall", "", f"Made {pd.Timestamp.now():%Y-%m-%d %H:%M}. Registered in TRACK 3.157 before the first run; plan in `docs/CONNECTED_RETESTS.md`, section 2. Every past trade of the frozen rules (`docs/selloff_rules.json`): sold at the open after the fall, "
            f"closed at the rule's exit; result after {COST_BP:.0f} bp of cost. A trade is marked by what arrived between the close of the fall day and the exit. Classes are known only after the trade: they explain a result, they cannot choose a trade. The forms that can be traded are in each rule's last tables.",
            "", f"Files read: {len(F8)} 8-K filings to {F8.accepted_ny.max():%Y-%m-%d}; {len(SC)} scored items of {SC.ticker.nunique()} companies; {len(fed)} Fed statement days; {len(rel)} large release days (CPI, PCE, payrolls, GDP). A company's own news has a direction only where the engine scored it; elsewhere it is 'direction not read'."]
    OUT.write_text("\n".join(head + L) + "\n"); OUTJ.write_text(json.dumps(J, indent=1, default=float))
    M.drop(columns=[c for c in M.columns if c.startswith("stop_")]).to_csv("data_provenance/selloff/news_after_trades.csv", index=False)
    print(f"-> {OUT}, {OUTJ}; one row per trade in data_provenance/selloff/news_after_trades.csv (not uploaded)")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("cmd", choices=["run"]); a = ap.parse_args()
    cmd_run()
