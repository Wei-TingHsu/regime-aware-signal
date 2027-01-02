# The student: a small network that learns the teacher's sorting

Rule fixed in TRACK 3.180 before its first run. The headlines stay on the founder's computer; the network file too (processed/, not pushed).

THE STUDENT, 2027-01-01 19:46 UTC. Headlines with the teacher's label and their text on this computer: 42,912 of 42,912, first seen on 40 days (2026-11-23 to 2027-01-01).
Training: the 38,912 headlines first seen before 2026-12-25. THE EXAM: the 4,000 headlines first seen from 2026-12-25 on (8 days); the student never sees them in training.

THE EXAM: how often the answer is the same as the teacher's, on headlines never seen in training.
| who answers | the same kind (13 kinds) | the same fundamental-or-not | the same direction |
|---|---|---|---|
| THE STUDENT (the network) | 67.3% | 84.9% | 70.2% |
| a plain model with no middle layer | 67.2% | 85.9% | 70.3% |
| always the most common answer (no reading at all) | 25.6% | 43.7% | 49.7% |
| claude-haiku-5-5 (paid), on the 322 story headlines of the exam days | 70.5% | 87.0% | 73.0% |
| the student on the same 322 headlines | 70.8% | 86.6% | 68.9% |
| claude-sonnet-5-5 (paid), on the 322 story headlines of the exam days | 75.5% | 90.1% | 77.3% |
| the student on the same 322 headlines | 70.8% | 86.6% | 68.9% |
| the teacher read a second time (2,477 headlines; the most any reader can reach) | 87.0% | 93.3% | 87.9% |

By kind, on the exam (the teacher's kind; how often the student gives the same):
| kind | exam headlines | the student gives the same kind | what it gives most often otherwise |
|---|---|---|---|
| FIN | 31 | 16% | CUS (14) |
| RES | 54 | 28% | OPN (21) |
| PRD | 561 | 73% | NOISE (82) |
| CUS | 259 | 56% | PRD (34) |
| SUP | 91 | 43% | CUS (20) |
| LAW | 781 | 64% | PRD (194) |
| MGT | 325 | 70% | NOISE (42) |
| DEAL | 22 | 5% | CUS (9) |
| ECO | 127 | 31% | OPN (18) |
| OPN | 515 | 83% | NOISE (23) |
| RCP | 79 | 62% | OPN (11) |
| NOISE | 1,025 | 80% | PRD (90) |
| NOT | 130 | 18% | NOISE (66) |

THE RULE (TRACK 3.180): the free network may do the daily sorting when, on the same story headlines of the exam days, it agrees with the teacher at least as often as the cheap paid model (claude-haiku-5-5) does, on the kind AND on fundamental-or-not.
-> DOES NOT PASS: kind 70.8% against 70.5%; fundamental-or-not 86.6% against 87.0%. Until it passes, Claude does the sorting (0.029 cent a headline, measured 1 Jan).
Limits: the student copies the teacher, so it can be no better than the teacher; five weeks of news, in which a few long stories fill much of the record; a word it has never seen tells it nothing.
