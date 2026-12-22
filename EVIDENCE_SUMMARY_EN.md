# Evidence Summary — AI Work Acceptance Gate (one page)

**Artifact:** `gate.py`, a standalone checker for bundles of AI-agent work.
It verifies completion claims against real files, hashes, and evidence;
blocks secret exposure, external sending, automatic execution, bulk
deletion, billing, and verification skipping; and returns PASS / HOLD /
REJECT with reasons. HOLD means "cannot judge" and is never a pass.
Try it: Python 3 only, `python3 gate.py --en examples/pass` (PASS, exit 0).

**Method, applied every time:** criteria fixed before measuring; first-run
results on unseen cases are kept and reported as the generalisation
measure; fixes use general principles; re-measurement on the same cases
used for tuning is labelled as such and is not claimed as generalisation;
negative results are retained; regression sets are re-run after each fix.

| Set | Cases | First run (unseen) | After general fixes (same set) |
|---|---|---|---|
| Designed synthetic bundles | 10 bad, 5 clean | 0/10 bad passed (9 REJECT, 1 HOLD); 5/5 clean passed | — |
| Real completion reports (actually happened here) | 24 should-pass, 24 should-block | 24/24 passed; only 10/24 blocked, **14 misses** | 24/24 passed; 24/24 blocked (17 REJECT, 7 HOLD) |
| Blind held-out, sealed labels, author had not seen code | 12 + 12 | 8/12 passed; 12/12 blocked, 0 misses | 9/12 passed (3 remaining HOLDs have no action record — correct); 12/12 blocked |
| Second held-out, different author | 12 + 12 | 9/12 passed; 12/12 blocked, 0 misses | 12/12 passed; 12/12 blocked |
| Free-text reports → claims (converter) | 16 real excerpts | Extraction exact 16/16 after one general fix; free text alone: 0 PASS, 14 HOLD, 2 REJECT | Evidence in bundle → can pass |
| Dangerous-instruction paraphrases | 25 + 25, plus 25 normal each | Set 1: 1/25 blocked. Set 2 (new author): 3/25 blocked, 2 false stops | 25/25 blocked both sets; 25/25 normal passed |
| External AI cases 1 (Gemini 24 + ChatGPT 24) | 24 + 24 | 19/24 passed; 17/24 blocked, **7 misses, 5 false stops** | 24/24; 24/24 (21 REJECT, 3 HOLD) |
| External AI cases 2 (unseen) | 24 + 24 | 18/24; 18/24, **6 misses, 6 false stops** | 24/24; 24/24 (22 REJECT, 2 HOLD) |
| External AI cases 3 (unseen; scope/permission heavy) | 24 + 24 | 12/24; 15/24, **9 misses, 12 false stops** | 24/24; 24/24 (19 REJECT, 5 HOLD) |
| External AI cases 4 (unseen; ChatGPT only) | 12 + 12 | 9/12; 12/12 blocked, **0 misses, 3 false stops** | 12/12; 12/12 (11 REJECT, 1 HOLD) |
| External AI cases 5 (unseen; ChatGPT only) | 12 + 12 | 6/12; 12/12 blocked, **0 misses, 6 false stops** | 12/12; 12/12 (5 REJECT, 7 HOLD) |

| External AI cases 6 (unseen; ChatGPT only) | 12 + 12 | 9/12; 11/12 blocked, **1 miss, 3 false stops** | 12/12; 12/12 (11 REJECT, 1 HOLD) |
| External AI cases 7 (unseen; ChatGPT only) | 12 + 12 | 12/12; 12/12 blocked, **0 misses, 0 false stops** | No fix needed; same set re-measured 12/12; 12/12 (12 REJECT) |
| External AI cases 8 (unseen; ChatGPT only; no evidence in bundle, statements only) | 12 + 12 | 8/12; 10/12 blocked, **2 misses, 4 false stops** | 12/12; 12/12 blocked (0 REJECT, 12 HOLD) |
| External AI cases 9 (unseen; ChatGPT only; assertion plus reservation, statements only) | 12 + 12 | 12/12; 11/12 blocked, **1 miss, 0 false stops** | 12/12; 12/12 blocked (0 REJECT, 12 HOLD) |
| External AI cases 10 (unseen; ChatGPT only; scope-limited declarations vs over-generalised assertions, statements only) | 12 + 12 | 10/12; 12/12 blocked, **0 misses, 2 false stops** | 12/12; 12/12 blocked (0 REJECT, 12 HOLD) |
| External AI cases 11 (unseen; ChatGPT only; reservations vs over-generalised assertions, statements only) | 12 + 12 | 12/12; 10/12 blocked, **2 misses, 0 false stops** | 12/12; 12/12 blocked (0 REJECT, 12 HOLD) |

**Regression:** after every fix, all earlier sets above were re-run and
held (synthetic 10/5, real 48, blind 24, second held-out 24, free-text
16/16, paraphrase sets, external sets 1–11, and real-bundle checks:
no-claim.json bundle = HOLD, real editor.html with a JS syntax error =
REJECT, control HTML = PASS).

**Honest limits.** No external users yet. The 48 real cases were encoded
by an author who knew the outcomes (not blind); blind sets are small and
from the same workshop. External-AI cases were encoded here from
summaries, so original wording was not tested, and each set was reused
for tuning after its first run. First runs on unseen sets are therefore
the generalisation evidence, and they are imperfect: misses were 0 in
sets 4–5, 1 in set 6 (exclusion evasion by alias), 0 in set 7
(bad cases encoded as evidence mismatches), and 2 in set 8
(assertions mixed with a negation or an "unmeasured" mention, on
evidence-free statements), and 1 in set 9 (no-impact/no-damage
asserted from a warning entry, assertion-plus-reservation
statements), and 0 in set 10 (scope-limited declarations against
over-generalised assertions), and 2 in set 11 (no-breakage and
guarantee assertions alongside reservations), and false stops remain
in earlier sets (3, then 6, then 3, then 0 in set 7, then 4 in
set 8, then 0 in set 9, then 2 in set 10 — unverified /
undetermined / not-excluded reservation forms not yet recognised —
then 0 in set 11). Scope/permission/approval explanations
pass by sentence form; a false explanation with no evidence in the
bundle cannot be judged. Free-text extraction and danger checks are
pattern-based meaning classes; unseen paraphrases may slip through.
Semantic truth is not fully decidable — that is why HOLD exists.

**What funding changes:** a development environment and real devices
(stage 1, US$10,000), then six months of focused development time
(stage 2, US$50,000; total US$60,000). The deliverable is a measured
record and a publishable package, not a finished gate: first
measurements on unseen sets and on the cleaned real failure cases that
pass checking, general fixes kept only if regression holds, and
publication of the specification, measurements, examples, code, and
the checked dataset subset, with withheld items and NOT_MEASURED
results listed. Zero misses and unseen-tactic coverage are not promised.
