"""record_23dec_expectation_model.py -- TRACK 3.163: the details of E-1, version 1, fixed before its first run. Safe to run twice."""
from pathlib import Path
t = Path("docs/TRACK.md"); s = t.read_text()
A = """

### 3.163 E-1, version 1, built; the details fixed before its first run (23 Dec 2026, 23:40)
**Why now.** The founder, 23 Dec 23:03: 'are we not capable of further proceeding others while we wait for window 1 and 4 simultaneously?' The listener and the watcher only collect; the third window is free. `src/expectation_model.py` is the model of `docs/EXPECTATION_MODEL.md` (3.161) on the items already scored.
**Fixed before the run, beyond 3.161.** Unit: one item per company and reaction session, the strongest score. An earlier item is one of the same thread whose reaction session came before, within D days; items of the same session are not 'earlier'. Only items with at least one earlier item enter, for today's model and for the new one alike. Kind of item: the reader's event type where the file gives it, otherwise results or event. Price before: the share minus the chip fund over the 5 sessions before. Fitted on the days before 1 Jan 2020, judged on the days from it. Gain = by how many per cent the new model's average squared error on the judged days is lower than today's. A cell needs 200 items to fit and 300 to judge. The 36 cells are judged together by their average gain; the luck check hands S and P to other items 2,000 times, the same mix for every cell, and the model passes when its average gain is above zero and larger than in 95% of the mixes. Also printed, for reading only: the gain with the surprise alone and with the price term alone at the centre (30 days, half-life 10 days, thread = the company, 1 session). Priors #288 (does not pass) and #289 (b3 below zero at the centre) stand as registered.
**Checked in the sandbox on made-up items only.** With a planted effect (the reaction follows the surprise) the model passed (gain +2.9% over the grid, b2 +1.6); with no effect it did not (gain -0.3%, as good in 68% of the mixes). The first real run is on the founder's laptop.
"""
if "### 3.163 E-1, version 1, built" not in s: t.write_text(s.rstrip("\n") + A); print("  TRACK.md: 3.163 added")
else: print("  TRACK.md: 3.163 already there -- skipped")
print("  src/expectation_model.py: " + ("present" if Path("src/expectation_model.py").exists() else "MISSING -- unzip again"))
