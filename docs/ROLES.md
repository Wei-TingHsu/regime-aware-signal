# Who does what: the engine as a company with a procedure

Written 23 Dec 2026 (TRACK 3.160) on the founder's request: 'explain the roles in a way like a official company regulator. Such as roles of: analysts, supervisors, regulators, amendment team ... just like the logic of backtest in Machine Learning where there is a proper procedure to follow to make things verified and improved. This way, I believe you can find what role is actually missing in the design.'

## The procedure in one line

collect -> read -> compare with what was expected -> propose a rule -> write it down first -> test -> judge -> record live -> supervise -> audit -> amend -> deliver.

Each step is a role. A role has one duty and one owner. A role with no owner is a gap, whatever the code around it does.

## The fourteen roles

| # | role | its one duty | who fills it today | state |
|---|---|---|---|---|
| 1 | Scouts (news desk) | bring every item in, as fast as it is published | the listener, the market-wide wire, the press file, the Gemini watcher | filled; weak: off whenever the laptop sleeps |
| 2 | Source officer | decide which sources are connected; keep the register | `docs/SOURCES.md`, the rule of 20 Nov, the first-publisher count of the Gemini watcher | filled |
| 3 | Analyst | read each item and score what it SAYS | the reader (Claude, a paid model) | filled; weak: no second opinion on a reading |
| 4 | Expectations desk | keep what the market expected or feared BEFORE each item: the open questions (a bill, a ruling, a results day) and what is already in the price | nobody | **MISSING** |
| 5 | Word clerk | notice new words that nobody registered | the key-word pool | filled |
| 6 | Researcher | propose a rule | the founder; Claude | filled |
| 7 | Registrar | write the rule, its grid and a prior down before the run | `docs/TRACK.md`, the priors, `scripts_applied/` | filled |
| 8 | Tester | run the test on the founder's laptop | the test modules, the Connected Retests | filled; the time-span method is not applied yet |
| 9 | Validator | judge pass or fail by rules fixed in advance: the whole grid, the luck check, 30 separate days | the verdict rules inside each test | filled; weak: the rules stand in many files, not on one page |
| 10 | Record keeper | write every live case down before its result | the forward records, the daily block | filled; weak: a person must run the block |
| 11 | Supervisor | watch that every part is alive, on time and not blind; raise an alarm | nobody (a heartbeat is written; nobody reads it) | **MISSING** |
| 12 | Internal auditor | prove that no record was changed; let an outsider check | the seal, `verify`, `docs/HOW_TO_VERIFY.md` | filled |
| 13 | Amendment committee | decide when a rule may be changed, re-tested or retired, and how | case by case in TRACK; no written procedure | **MISSING** as a procedure |
| 14 | Customer desk | deliver each signal to a user and log the delivery | the page shows; nothing is delivered | **MISSING** (the founder's open decision) |

Ten roles are filled, four are missing. The 'five parts' of 22 Dec (listener, reader, detector, Gemini watcher, key-word pool) are the tools of roles 1, 3 and 5 only. The old news-index detector is retired once the Gemini watcher has run for a week next to it.

## The same procedure in the words of machine learning

| step in machine learning | here | role |
|---|---|---|
| collect the data | news and prices arrive | 1, 2 |
| label the data | the reader scores each item | 3 |
| build the inputs | what was expected before; new words | 4, 5 |
| choose a model | a rule is proposed | 6 |
| fix the plan before the run | registration with a prior | 7 |
| training span | the period that gave the idea | 8 |
| validation span | an earlier similar period; the luck check | 9 |
| test set | the forward record | 10 |
| monitoring | is every part alive; does a rule's period still hold | 11 |
| audit | the seal | 12 |
| change control | a new version of a rule | 13 |
| deployment | delivery to a user | 14 |

## What the four missing roles would do, in the order to build them

| order | role | what its absence has cost | first thing it does |
|---|---|---|---|
| 1 | Supervisor | the daily block ran on 0 of 13 days; the listener held no item for a week and nobody was told; the fast rules lost four events | one line every morning: which part ran, which did not, since when; a red line on the page when the listener is blind |
| 2 | Expectations desk | the reader calls a bill 'bad' by its text; whether traders feared worse or hoped for better is not recorded anywhere | J24 measures expectation from the price before the item (built 23 Dec); then a list of open questions, each with what is feared, closed when the outcome arrives |
| 3 | Amendment committee | rules have been changed by decision of the day | the one-page procedure below |
| 4 | Customer desk | nothing reaches a user without the page being open | the trial feed, when the founder decides |

## The amendment procedure (draft for the founder to accept or change)

1. A rule may be changed only after its registered verdict, or when its end condition is met.
2. A change makes a NEW version (SS-2a becomes SS-2a.v2). The new version starts its own forward record at zero. The old version's record stays visible for ever.
3. A change needs a stated cause from outside the rule's own results (a new condition, a different span from `docs/TIME_SPANS.md`). 'It lost money' alone is a reason to retire, not to tune.
4. One amendment per verdict.
5. A rule is retired when it fails its verdict or its end condition is met. Retired rules stay in the list with their record.
