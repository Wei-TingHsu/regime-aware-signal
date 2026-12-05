"""seen_delay.py -- why the listener sees news late, and a faster route for the slow companies (TRACK 3.150).

SP-1 (TRACK 3.149) showed that most of the move after a results release is over within minutes, and the listener's log showed that the delay is in
SEEING an item (middle about 170 minutes), not in reading it (6 seconds). Two things are not known and this file measures them:

  probe    For the companies with no fast live source (Intel, Amazon, CrowdStrike, SanDisk, Micron, NVIDIA, Alphabet, TSMC) it asks each company's OWN
           investor-relations feed -- the route AMD and Meta already use, which needs no licence from a news wire. For every address: does it answer,
           how many items, does it print the time of day, how fresh is the newest item, and, where a results release in the feed matches one on disk,
           how many minutes the feed's time is before or after the SEC's stamp. The addresses follow the two patterns such sites use; they are from
           Claude's memory and are unverified until this runs. Read-only, free, about a minute.
  uptime   From the heartbeat the listener now writes on every pass: for how much of the time was the listener actually running? And for every item
           in the live log: was it running at the minute the item was published? That separates 'the source was slow' from 'we were not looking'.

    python -m src.seen_delay probe
    python -m src.seen_delay uptime
"""
from __future__ import annotations
import argparse, csv, json, re, time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

NY = ZoneInfo("America/New_York"); LIVE = Path("data_provenance/live"); BEAT = LIVE / "heartbeat.json"; UP = LIVE / "uptime.csv"; DOCS = Path("docs"); GAP = 120      # a pause of more than 120 seconds between two passes = the listener was not running
HOSTS = {"INTC": ["www.intc.com"], "AMZN": ["ir.aboutamazon.com", "press.aboutamazon.com"], "CRWD": ["ir.crowdstrike.com"], "SNDK": ["investor.sandisk.com"], "MU": ["investors.micron.com"],
         "NVDA": ["investor.nvidia.com"], "GOOG": ["abc.xyz"], "TSM": ["investor.tsmc.com", "pr.tsmc.com"]}
PATTERNS = ["/rss/news-releases.xml", "/rss/pressrelease.aspx", "/news-events/press-releases/rss", "/feed/"]
RX_RESULTS = r"quarter|results|earnings|\bQ[1-4]\b|fiscal"


# ------------------------------------------------------------------------------------------------ heartbeat (called by the listener on every pass)
SLOW = LIVE / "slow_passes.csv"; SLOW_S = 60.0      # a pass longer than this is written down with its slowest step


def beat(seconds: float = 0.0, took: dict | None = None):
    """one call per pass. Keeps the current running stretch in heartbeat.json; when a pass comes more than GAP seconds after the one before
    (the laptop slept, or the listener was stopped and started), the finished stretch is added to uptime.csv and a new one begins."""
    now = datetime.now(timezone.utc); LIVE.mkdir(parents=True, exist_ok=True); st = None
    if BEAT.exists():
        try: st = json.loads(BEAT.read_text())
        except Exception: st = None
    if seconds and seconds > SLOW_S:      # 5 Dec 2026: the heartbeat showed pauses of 6 to 25 minutes every hour while the listener ran; this names the step that took the time
        try:
            top = sorted((took or {}).items(), key=lambda kv: -kv[1])[:3]; new = not SLOW.exists()
            with SLOW.open("a", newline="") as f:
                w = csv.writer(f)
                if new: w.writerow(["pass_ended_utc", "pass_seconds", "slowest_step", "its_seconds", "second", "its_seconds_2", "third", "its_seconds_3"])
                w.writerow([now.isoformat(), round(seconds)] + [x for k, v in top for x in (k, round(v))])
            print(f"   .. SLOW PASS: {seconds:.0f} seconds; slowest: " + "; ".join(f"{k} {v:.0f} s" for k, v in top))
        except Exception: pass
    if st: st["passes"] = int(st.get("passes", 0)) + 1; st["pass_seconds"] = float(st.get("pass_seconds", 0)) + float(seconds or 0)
    if st and (now - datetime.fromisoformat(st["last"])).total_seconds() <= GAP: st["last"] = now.isoformat()
    else:
        if st:
            new = not UP.exists()
            with UP.open("a", newline="") as f:
                w = csv.writer(f)
                if new: w.writerow(["start_utc", "end_utc"])
                w.writerow([st["start"], st["last"]])
        st = dict(start=now.isoformat(), last=now.isoformat())
    BEAT.write_text(json.dumps(st))


def _stretches() -> list:
    out = []
    if UP.exists():
        for r in csv.DictReader(UP.open()):
            try: out.append((datetime.fromisoformat(r["start_utc"]), datetime.fromisoformat(r["end_utc"])))
            except Exception: continue
    if BEAT.exists():
        try: st = json.loads(BEAT.read_text()); out.append((datetime.fromisoformat(st["start"]), datetime.fromisoformat(st["last"])))
        except Exception: pass
    return sorted(out)


def cmd_uptime():
    S = _stretches()
    if not S: print("no heartbeat yet: restart the listener in Window 1 (it writes one from the next pass), then run this again after some hours"); return
    first, last = S[0][0], S[-1][1]; span = (last - first).total_seconds(); up = sum((b - a).total_seconds() for a, b in S)
    gaps = [(S[i + 1][0] - S[i][1]).total_seconds() / 60 for i in range(len(S) - 1)]; short = [g for g in gaps if g <= 30]; long_ = [g for g in gaps if g > 30]
    print(f"  pauses between passes of more than {GAP // 60} minutes: {len(gaps)}. Up to 30 minutes (most likely ONE SLOW PASS while the listener ran): {len(short)}, {sum(short) / 60:.1f} hours in all, middle {sorted(short)[len(short) // 2] if short else 0:.0f} minutes. Longer (asleep or stopped): {len(long_)}, {sum(long_) / 60:.1f} hours in all.")
    if SLOW.exists():
        try:
            import collections
            R = list(csv.DictReader(SLOW.open())); c = collections.Counter(r["slowest_step"] for r in R); secs = sorted(float(r["pass_seconds"]) for r in R)
            print(f"  slow passes written down (over {SLOW_S:.0f} seconds): {len(R)}; middle {secs[len(secs) // 2]:.0f} seconds, longest {secs[-1]:.0f}; the slowest step was: " + "; ".join(f"{k} ({v} times)" for k, v in c.most_common(5)))
        except Exception: pass
    L = ["# Was the listener running?", "", f"From the heartbeat the listener writes on every pass (TRACK 3.150). A pause of more than {GAP} seconds between two passes ends a stretch. A pause of some minutes is most likely one slow pass while the listener ran (see `data_provenance/live/slow_passes.csv`); a pause of hours is the laptop asleep or the listener stopped.", "",
         f"**Heartbeat on record from {first.astimezone(NY):%Y-%m-%d %H:%M} to {last.astimezone(NY):%Y-%m-%d %H:%M} New York: running for {up / 3600:.1f} of {span / 3600:.1f} hours ({up / span:.0%}).**" if span > 0 else "**The heartbeat has only just started.**", "",
         "| passes following each other from (New York) | to (New York) | hours | then no pass for, hours |", "|---|---|---|---|"]
    for i, (a, b) in enumerate(S):
        off = "" if i + 1 == len(S) else "%.1f" % ((S[i + 1][0] - b).total_seconds() / 3600)
        L.append(f"| {a.astimezone(NY):%Y-%m-%d %H:%M} | {b.astimezone(NY):%Y-%m-%d %H:%M} | {(b - a).total_seconds() / 3600:.1f} | {off} |")
    print(L[4].replace("**", ""))
    # every live item published since the heartbeat began: was the listener running at that minute?
    ev = LIVE / "events.jsonl"; rows = []
    if ev.exists():
        for ln in ev.read_text().splitlines():
            try: d = json.loads(ln); p = d.get("published"); sn = d.get("seen")
            except Exception: continue
            if not p or not sn: continue
            try: p = datetime.fromisoformat(str(p).replace(" ", "T")); sn = datetime.fromisoformat(str(sn).replace(" ", "T"))
            except Exception: continue
            p = p if p.tzinfo else p.replace(tzinfo=timezone.utc); sn = sn if sn.tzinfo else sn.replace(tzinfo=timezone.utc)
            if p < first: continue
            rows.append(dict(p=p, delay=(sn - p).total_seconds() / 60, up=any(a <= p <= b for a, b in S), src=str(d.get("source", "")).split(":")[0], tk=d.get("ticker", ""), title=str(d.get("title", ""))[:60]))
    if rows:
        on = [r for r in rows if r["up"]]; off = [r for r in rows if not r["up"]]; med = lambda v: sorted(v)[len(v) // 2] if v else float("nan")
        L += ["", f"## Items published since the heartbeat began: {len(rows)}", "", f"- published while the listener WAS running: {len(on)}; from publication to seeing it, middle {med([r['delay'] for r in on]):.0f} minutes -- this part is the source's own delay",
              f"- published while it was NOT running: {len(off)}; middle {med([r['delay'] for r in off]):.0f} minutes -- this part is ours", "", "| published (New York) | who | first source | listener running then | minutes until seen | title |", "|---|---|---|---|---|---|"]
        L += [f"| {r['p'].astimezone(NY):%Y-%m-%d %H:%M} | {r['tk']} | {r['src']} | {'yes' if r['up'] else 'NO'} | {r['delay']:.0f} | {r['title'].replace('|', '/')} |" for r in sorted(rows, key=lambda r: r["p"])]
        print(f"  items published since the heartbeat began: {len(rows)}; while running: {len(on)} (middle {med([r['delay'] for r in on]):.0f} minutes until seen); while NOT running: {len(off)} (middle {med([r['delay'] for r in off]):.0f} minutes)")
    else: L += ["", "No live item has been published since the heartbeat began."]; print("  no live item published since the heartbeat began")
    DOCS.mkdir(exist_ok=True); (DOCS / "listener_uptime.md").write_text("\n".join(L) + "\n"); print("-> docs/listener_uptime.md")


# ------------------------------------------------------------------------------------------------ probe of the companies' own feeds
def cmd_probe():
    from src import news_listener as N
    try:
        import pandas as pd
        S = pd.read_csv("processed/ai_earnings_scores.csv", parse_dates=["accepted_ny"])
    except Exception: S = None
    now = datetime.now(timezone.utc); rows = []
    print(f"Asking the own investor feeds of {len(HOSTS)} companies, {sum(len(h) for h in HOSTS.values()) * len(PATTERNS)} addresses, once each. Free, read-only; nothing of the engine is changed. About a minute.")
    for tk, hosts in HOSTS.items():
        for h in hosts:
            for pat in PATTERNS:
                url = f"https://{h}{pat}"; time.sleep(0.6)
                try: I = N.feed_items(N.fetch(url, timeout=25))
                except SystemExit: raise
                except Exception as ex: rows.append(dict(tk=tk, url=url, ok=False, why=f"{type(ex).__name__}: {str(ex)[:50]}")); print(f"  NO      | {tk} | {url} | {type(ex).__name__}: {str(ex)[:50]}"); continue
                ts = sorted(x["published"] for x in I if x.get("published"))
                if not I: rows.append(dict(tk=tk, url=url, ok=False, why="answers, but not as a feed (no items)")); print(f"  NO      | {tk} | {url} | answers, but not as a feed"); continue
                clock = sum(1 for t in ts if (t.astimezone(NY).hour, t.astimezone(NY).minute) != (0, 0)); newest = ts[-1] if ts else None; lags = []
                if S is not None:
                    for x in I:
                        if not x.get("published") or not re.search(RX_RESULTS, x["title"], re.I): continue
                        p = x["published"].astimezone(NY).replace(tzinfo=None); c = S[(S.ticker == tk) & (abs(S.accepted_ny - p) <= timedelta(hours=3))]
                        if len(c): lags.append((c.accepted_ny.iloc[0] - p).total_seconds() / 60)
                r = dict(tk=tk, url=url, ok=True, n=len(I), timed=len(ts), clock=clock, newest=newest, lags=lags, sample=max(I, key=lambda x: x.get("published") or datetime(1970, 1, 1, tzinfo=timezone.utc))["title"][:80]); rows.append(r)
                nw = "n/a" if not newest else newest.astimezone(NY).strftime("%d %b %Y %H:%M") + " New York"
                print(f"  ANSWERS | {tk} | {url} | {len(I)} items, time of day on {clock} of {len(ts)}, newest {nw}" + (f"; results releases matched with the SEC stamp: {len(lags)}, feed earlier by {sorted(lags)[len(lags) // 2]:.0f} minutes (middle)" if lags else "") + f" | {r['sample']}")
    good = [r for r in rows if r["ok"] and r["clock"] >= max(1, r["timed"] // 2) and r["newest"] and (now - r["newest"]).days <= 120]
    L = ["# The slow companies' own investor feeds: the probe", "", f"Asked once each on {now.astimezone(NY):%Y-%m-%d %H:%M} New York (TRACK 3.150). USABLE = it answers as a feed, prints the time of day on at least half of its items, and its newest item is under 120 days old. "
         "'Feed earlier by' = the SEC's stamp minus the feed's time for a results release found in both; a plus means the feed's time is earlier.", "", "| company | address | answer | items | time of day on | newest (New York) | feed earlier than the SEC stamp, minutes (middle; releases) | usable |", "|---|---|---|---|---|---|---|---|"]
    for r in rows:
        if r["ok"]:
            nw = "n/a" if not r["newest"] else r["newest"].astimezone(NY).strftime("%Y-%m-%d %H:%M"); lg = "none matched" if not r["lags"] else "%.0f; %d" % (sorted(r["lags"])[len(r["lags"]) // 2], len(r["lags"])); use = "YES" if r in good else "no"
            L.append(f"| {r['tk']} | {r['url']} | answers | {r['n']} | {r['clock']} of {r['timed']} | {nw} | {lg} | {use} |")
        else: L.append(f"| {r['tk']} | {r['url']} | {r['why']} | | | | | no |")
    have = sorted({r["tk"] for r in good}); L += ["", f"**Companies with a usable own feed: {', '.join(have) if have else 'none'}. Without one: {', '.join(sorted(set(HOSTS) - set(have))) or 'none'}.**"]
    DOCS.mkdir(exist_ok=True); (DOCS / "own_feeds_probe.md").write_text("\n".join(L) + "\n")
    print(f"=> companies with a usable own feed: {', '.join(have) if have else 'none'}; without one: {', '.join(sorted(set(HOSTS) - set(have))) or 'none'}. -> docs/own_feeds_probe.md")
    print("   Nothing was connected to the listener. Paste this to Claude.")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("cmd", choices=["probe", "uptime"]); a = ap.parse_args(); {"probe": cmd_probe, "uptime": cmd_uptime}[a.cmd]()
