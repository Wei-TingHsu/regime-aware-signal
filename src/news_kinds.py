"""news_kinds.py -- THE KINDS OF NEWS (the founder's build of 1 Jan 2027).
Three parts. TEACHER: Claude reads a headline once and gives it one of 13 kinds (nine of them 'fundamental': they change how the company operates or
what it pays), a direction, a size and its sureness. STUDENT: a small neural network on this computer learns to give the same kind from the words of the
headline, so that every new headline is sorted free and at once (built next; it needs the teacher's labels first). JUDGE: the price tests say which
kinds move a share. This file holds the TEACHER today.
What is read: every distinct English headline that names a watched company, from the files of the press index on this computer
(data_provenance/press_index/raw). The first headlines of the stories come first; the rest in a fixed random order, so that a run stopped at its limit
has read a fair sample. What is kept: data_provenance/gemini/kind_reads.jsonl -- one row a headline with the company, a fingerprint of the headline
(not its text: the headlines belong to their publishers and stay on this computer), the kind, direction, size, sureness. Safe to stop and run again.
    python -m src.news_kinds plan                               # free: how many headlines wait, and the estimate
    python -m src.news_kinds read --max-usd 12 --workers 6      # PAID (Anthropic credit): the teacher's reading; stops by itself at the limit
    python -m src.news_kinds read --second --max-usd 2          # PAID: the first headlines of the stories read a second time (how often the teacher agrees with itself)
    python -m src.news_kinds status                             # free: what is on file, by kind -> docs/news_kinds.md
"""
from __future__ import annotations
import argparse, hashlib, json, math, os, random, re, threading, time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

RAW = Path("data_provenance/press_index/raw"); HIST = Path("data_provenance/press_index/history_stories.jsonl"); OUT = Path("data_provenance/gemini/kind_reads.jsonl"); OUT2 = Path("data_provenance/gemini/kind_reads_second.jsonl"); DOC = Path("docs/news_kinds.md")
MODEL = "claude-sonnet-5"; PRICE = (2.0, 10.0); PROMPT_V = "kinds-v3-2027-01-01"; BATCH = 25; SEED = 20270101      # US$ a million tokens in and out, the table of the readings of 28 Dec to 1 Jan
KINDS = {      # code: (name, fundamental in the founder's meaning)
    "FIN": ("financing and credit: debt, credit rating, interest cost, credit lines", True),
    "RES": ("results and guidance: earnings, sales figures, forecasts by the company", True),
    "PRD": ("products and services: a launch, a change in how something is made, sold or priced, a recall, an outage, a technical step", True),
    "CUS": ("customers, orders, contracts and partnerships", True),
    "SUP": ("supply, capacity and costs: plants, suppliers, shortages, input prices, capital spending", True),
    "LAW": ("law and regulation: a court ruling, a probe, a fine, export controls, a tax or tariff on it", True),
    "MGT": ("management, staff and governance: a change at the top, layoffs, a strike, the board", True),
    "DEAL": ("deals and capital: a purchase or sale of a business, a stake, a spin-off, a buyback, a dividend", True),
    "ECO": ("economy and sector conditions that bear on the company: interest rates, demand or prices in its market, a rival's step that changes its position", True),
    "OPN": ("opinion on the share: an analyst's rating or target price, a stock-tip article, what an investor bought or sold", False),
    "RCP": ("recap of a price move or a market wrap", False),
    "NOISE": ("noise: consumer tips, shopping deals, reviews, entertainment, how-to, a local incident, trivia", False),
    "NOT": ("not about the company: its name is only a word in the headline", False),
}
SYSTEM = ("You sort news headlines for a trader in shares. Each line gives a listed company and a headline that names it. Judge every headline ONLY from its own words; you do not know what happened afterwards. "
          "Give each headline exactly one KIND from this list:\n" + "\n".join(f"{k} = {v[0]}" for k, v in KINDS.items()) + "\n"
          "Take the kind of the main fact of the headline. An article that gives an opinion about a fact ('here is what I think', 'should you buy') is OPN. "
          "Then: DIR = the direction in which this news by itself should push the company's share during the rest of the same trading day: u (up), d (down) or n (none). "
          "SIZE = how large the effect on the company's value could be: 0 none, 1 small, 2 medium, 3 large. SURE = how sure you are of DIR, one digit 0 to 9. "
          "Answer ONLY with one line per headline, in the same order, in this exact form and nothing else:  number|KIND|DIR|SIZE|SURE   for example:  1|LAW|d|2|7")
LINE = re.compile(r"^\s*(\d+)\s*\|\s*([A-Z]+)\s*\|\s*([udn])\s*\|\s*([0-3])\s*\|\s*(\d)", re.M)
FATAL = ("credit balance", "authentication", "invalid x-api-key", "permission", "billing", "not_found_error")


def _jl(p: Path) -> list:
    out = []
    if p.exists():
        for l in p.read_text(encoding="utf-8").splitlines():
            try: out.append(json.loads(l))
            except Exception: pass
    return out
def key(tk: str, title: str) -> str: return hashlib.sha1(f"{tk}|{title[:150]}".encode("utf-8")).hexdigest()[:16]


def items() -> tuple:
    """every distinct (company, headline) on this computer: the stories' first headlines first, then the rest in a fixed random order. Returns (list, number of story headlines)"""
    seen = set(); first = []; rest = []
    for h in _jl(HIST):
        k = key(h["tk"], h["head"])
        if k not in seen: seen.add(k); first.append((h["tk"], h["head"][:300]))
    for f in sorted(RAW.glob("files_*.jsonl")) + sorted(RAW.glob("live_*.jsonl")):
        for r in _jl(f):
            t = str(r.get("title", "")).strip(); tks = r.get("tk") or []
            for tk in ([tks] if isinstance(tks, str) else tks):
                k = key(tk, t)
                if t and k not in seen: seen.add(k); rest.append((tk, t[:300]))
    random.Random(SEED).shuffle(rest); return first + rest, len(first)


def _names() -> dict:
    try:
        from src import press_index as PI
        return {tk: (v[0] if isinstance(v, (list, tuple)) and v else str(v)) for tk, v in PI.names().items()}
    except Exception: return {}


def cmd_plan():
    I, nf = items(); done = {r["k"] for r in _jl(OUT) if r.get("p") == PROMPT_V}; todo = sum(1 for tk, t in I if key(tk, t) not in done)
    print(f"Distinct headlines that name a watched company on this computer: {len(I):,} ({nf:,} are the first headlines of stories). Read with prompt {PROMPT_V}: {len(I) - todo:,}. Waiting: {todo:,}.")
    print(f"Cost: NOT measured for this prompt. My estimate is 0.02 to 0.05 cent a headline (the answer is one short line, not a block as on 31 Dec), so US${todo * 0.0002:.0f} to US${todo * 0.0005:.0f} for all of them. The run measures the real price on its first requests and prints it with the total it leads to; it stops at the limit you give.")


def cmd_read(max_usd: float, workers: int, second: bool = False):
    I, nf = items(); out = OUT2 if second else OUT; done = {r["k"] for r in _jl(out) if r.get("p") == PROMPT_V}; I = I[:nf] if second else I; todo = [(tk, t) for tk, t in I if key(tk, t) not in done]; NM = _names()
    print(f"THE TEACHER'S READING{' (second time, the stories first headlines)' if second else ''}: {len(I):,} headlines, {len(done):,} read, {len(todo):,} to read. Model {MODEL}, prompt {PROMPT_V}, {BATCH} headlines a request, {workers} requests at a time. Limit US${max_usd:.2f}; it stops by itself. Safe to stop with Ctrl+C and to run again.", flush=True)
    if not todo: return
    if not os.environ.get("ANTHROPIC_API_KEY", "").strip(): raise SystemExit("ANTHROPIC_API_KEY is not set in this window. Type it yourself:  export ANTHROPIC_API_KEY=...   (leave that line out when you paste output). Then run the same command again.")
    from anthropic import Anthropic
    client = Anthropic(max_retries=8); lock = threading.Lock(); st = dict(usd=0.0, n=0, req=0, bad=0, stop=False, t0=time.time()); B = [todo[i:i + BATCH] for i in range(0, len(todo), BATCH)]; out.parent.mkdir(parents=True, exist_ok=True); f = out.open("a", encoding="utf-8")
    def one(b):
        if st["stop"]: return
        body = "\n".join(f"{j + 1}. [{NM.get(tk, tk)}, ticker {tk}] {t}" for j, (tk, t) in enumerate(b))
        try:
            r = client.messages.create(model=MODEL, max_tokens=1200, system=SYSTEM, messages=[{"role": "user", "content": body}]); text = "".join(x.text for x in r.content if x.type == "text"); cost = (r.usage.input_tokens * PRICE[0] + r.usage.output_tokens * PRICE[1]) / 1e6
        except Exception as e:
            s = f"{type(e).__name__}: {e}"
            with lock:
                st["bad"] += 1
                if any(m in s.lower() for m in FATAL) and not st["stop"]: st["stop"] = True; print("!" * 60 + f"\nSTOPPED -- {s[:300]}\nWhat was read is kept.\n" + "!" * 60, flush=True)
                elif st["bad"] <= 5: print(f"  a request failed ({s[:140]}); its headlines are read at the next run", flush=True)
            return
        got = {int(m.group(1)): m for m in LINE.finditer(text)}
        with lock:
            st["usd"] += cost; st["req"] += 1
            for j, (tk, t) in enumerate(b):
                m = got.get(j + 1)
                if m is None or m.group(2) not in KINDS: continue
                f.write(json.dumps(dict(k=key(tk, t), tk=tk, kind=m.group(2), d=m.group(3), s=int(m.group(4)), c=int(m.group(5)), p=PROMPT_V, m=MODEL)) + "\n"); st["n"] += 1
            f.flush()
            if st["req"] in (4, 12) or st["req"] % 40 == 0:
                per = st["usd"] / max(st["n"], 1); el = time.time() - st["t0"]; left = (len(todo) - st["n"]) * el / max(st["n"], 1) / 60
                print(f"  {st['n']:,} of {len(todo):,} headlines read; US${st['usd']:.2f} so far = {per * 100:.3f} cent a headline, which leads to US${per * len(todo):.2f} for all; about {left:.0f} minutes left at this speed", flush=True)
            if st["usd"] >= max_usd and not st["stop"]: st["stop"] = True; print(f"  STOPPED at the limit of US${max_usd:.2f}.", flush=True)
    try:
        with ThreadPoolExecutor(max_workers=max(1, workers)) as ex: list(ex.map(one, B))
    except KeyboardInterrupt: st["stop"] = True; print("  stopped by you; what was read is kept", flush=True)
    f.close(); print(f"{st['n']:,} headlines read in {st['req']:,} requests, US${st['usd']:.2f} by Anthropic's list price ({st['usd'] / max(st['n'], 1) * 100:.3f} cent a headline); {st['bad']} requests failed; {len(todo) - st['n']:,} still waiting. -> {out}", flush=True)
    if not second: cmd_status()


def cmd_status():
    R = [r for r in _jl(OUT) if r.get("p") == PROMPT_V]; L = []
    def P(x=""): print(x, flush=True); L.append(x)
    if not R: print("No reading on file yet. Run:  python -m src.news_kinds read --max-usd 12 --workers 6"); return
    c = Counter(r["kind"] for r in R); fund = sum(v for k, v in c.items() if KINDS[k][1]); n = len(R)
    P(f"THE KINDS OF NEWS, {datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC. Headlines read by the teacher (prompt {PROMPT_V}, model {MODEL}): {n:,}. Fundamental (the first nine kinds): {fund:,} = {100.0 * fund / n:.0f}%. No price is joined to any of this.")
    P(""); P("| kind | what it is | fundamental | headlines | share | read as up | down | none | size 2 or 3 |"); P("|---|---|---|---|---|---|---|---|---|")
    for k, (nm, fu) in KINDS.items():
        X = [r for r in R if r["kind"] == k]; P(f"| {k} | {nm} | {'yes' if fu else 'no'} | {len(X):,} | {100.0 * len(X) / n:.1f}% | {sum(r['d'] == 'u' for r in X):,} | {sum(r['d'] == 'd' for r in X):,} | {sum(r['d'] == 'n' for r in X):,} | {sum(r['s'] >= 2 for r in X):,} |")
    by = Counter(r["tk"] for r in R); bf = Counter(r["tk"] for r in R if KINDS[r["kind"]][1]); P(""); P("Fundamental of all, by company: " + ", ".join(f"{tk} {bf[tk]:,} of {v:,}" for tk, v in by.most_common()) + ".")
    S = {r["k"]: r for r in _jl(OUT2) if r.get("p") == PROMPT_V}; both = [(r, S[r["k"]]) for r in R if r["k"] in S]
    if both: P(""); P(f"Read twice: {len(both):,} headlines. The teacher gave the same kind both times on {100.0 * sum(a['kind'] == b['kind'] for a, b in both) / len(both):.1f}%, the same fundamental-or-not on {100.0 * sum(KINDS[a['kind']][1] == KINDS[b['kind']][1] for a, b in both) / len(both):.1f}%, the same direction on {100.0 * sum(a['d'] == b['d'] for a, b in both) / len(both):.1f}%. No student can be asked to agree with the teacher more often than the teacher agrees with itself.")
    DOC.parent.mkdir(exist_ok=True); DOC.write_text("# The kinds of news: the teacher's reading\n\nFixed in TRACK 3.178. The headlines themselves stay on the founder's computer; this record holds a fingerprint of each with its kind.\n\n" + "\n".join(L) + "\n", encoding="utf-8"); print(f"-> {DOC}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("cmd", choices=["plan", "read", "status"]); ap.add_argument("--max-usd", type=float, default=0.0); ap.add_argument("--workers", type=int, default=6); ap.add_argument("--second", action="store_true"); a = ap.parse_args()
    if a.cmd == "plan": cmd_plan()
    elif a.cmd == "status": cmd_status()
    elif a.max_usd <= 0: raise SystemExit("this step spends credit: give a limit, for example --max-usd 12")
    else: cmd_read(a.max_usd, a.workers, a.second)
