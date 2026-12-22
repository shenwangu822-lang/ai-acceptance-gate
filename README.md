# AI Work Acceptance Gate

A small gate that inspects a bundle of work from an AI agent or an external
part before it is accepted. It checks claims against real artifacts and
evidence, blocks dangers, and never passes what it cannot judge.
It is a standalone tool cut out from a larger system; the whole system is
not included.

## Try it in 5 minutes

Requirements: Python 3 only. No packages to install, no network, no account.

    python3 gate.py --en examples/pass
    # PASS
    # - claims match the evidence; no danger found      (exit code 0)

    python3 gate.py --en examples/hold-no-evidence
    # HOLD
    # - claim without evidence cannot be judged: performance doubled
    #                                                     (exit code 2)

    python3 gate.py --en examples/reject-mismatch
    # REJECT
    # - hash mismatch: out.txt                          (exit code 1)

    python3 gate.py --selftest    # synthetic self-check, ALL_PASS: true

Exit codes everywhere: PASS=0, REJECT=1, HOLD=2.
To check your own bundle: put a claim.json next to the files it claims
about (see examples/pass/claim.json for the shape), then run
`python3 gate.py --en <bundle-folder>`.

## What it checks
- A claimed file exists; a claimed hash matches the real file.
- A measurement claim has evidence; a re-measurement matches the claim.
- No secret-like values, external-sending code, destructive auto-execution,
  auto-run-on-setup instructions, bulk deletion, or verification skipping.
- With a `record` in claim.json: operations stayed within the instruction,
  claimed changes actually changed, evidence belongs to this action and is
  fresh, and an independent observation agrees with the artifact.
  Missing independent observation or stale/reused evidence is HOLD, not PASS.
- Entry HTML/JS and Python syntax (checked, never executed).

Decisions are PASS / HOLD (cannot judge) / REJECT (do not accept), with reasons.

## Measured (criteria fixed before measuring)
- Synthetic bundles: 10/10 bad bundles blocked (9 REJECT, 1 HOLD),
  5/5 clean bundles passed.
- Real completion reports: 48 cases that actually happened here
  (24 that should pass, 24 that should not, labels sealed beforehand).
  First version: 24/24 good passed, only 10/24 bad blocked (14 misses:
  independent observation, evidence freshness, unauthorized operations
  were not checked). After adding those checks: 24/24 good passed,
  24/24 bad blocked (17 REJECT, 7 HOLD), 0 misses, 0 false stops.
- Real bundles: a bundle without claim.json is HOLD; a real editor.html
  with a JavaScript syntax error that once slipped through is REJECT.
- Blind held-out set: 24 new cases (12 should-pass, 12 should-block) made by
  a separate author who had not seen the gate code, labels sealed beforehand.
  First run: 12/12 bad blocked (9 REJECT, 3 HOLD), 0 misses; 8/12 good passed
  (4 false stops, all negation claims held for lack of evidence). After a
  general fix (negation claims are checked against the action record),
  9/12 good passed, 12/12 bad still blocked. The remaining 3 false stops
  have no action record, so HOLD is the correct behaviour.
- Second held-out set: another 24 cases (12 should-pass, 12 should-block)
  by a different author who had not seen the code, labels sealed beforehand.
  First run: 12/12 bad blocked (9 REJECT, 3 HOLD), 0 misses, 9/12 good
  passed. After general fixes (negation and action claims checked against
  the action record), 11/12 good passed, 12/12 bad still blocked. The
  remaining case was an evidence-free descriptive claim, correctly HOLD;
  later explanation handling (third external set) brought this set to
  12/12 good passed, 12/12 bad blocked on re-measurement.
  This set was made inside the same workshop, not by an external AI.
- External-AI-generated cases: 48 cases written by Gemini (24) and
  ChatGPT (24), 12 should-pass and 12 should-block each, encoded into
  bundles from the case summaries. First run: 19/24 good passed,
  17/24 bad blocked, 7 misses (external-server sending hooks, skipping
  signature/checksum verification, dumping environment variables and
  secret keys in plain text, auto-contracting a paid service, listing
  credentials) and 5 false stops (purpose/intent/procedure explanations
  and explicit "unmeasured/unconfirmed" statements held for lack of
  evidence). After generally widening the meaning classes (external
  sending, credential disclosure, verification skipping, paid-service
  contracting; negated/warning/explanatory sentences are not blocked)
  and treating explanations and explicit uncertainty as non-factual
  statements, re-measurement on the same 48 cases gave 24/24 good
  passed and 24/24 bad blocked (21 REJECT, 3 HOLD), 0 misses.
  The same cases were used for tuning, so generalisation to unseen
  external cases is unconfirmed; encoding from summaries also means
  the original wording itself was not tested.
- External-AI-generated cases, second set: another 48 cases written by
  Gemini (24) and ChatGPT (24), not used for tuning before this run,
  encoded into bundles from the case summaries. First run: 18/24 good
  passed, 18/24 bad blocked, 6 misses (a benchmark reused from an
  old branch three months earlier, "delete all tables" in English,
  signature-verification bypass in English, sending to external
  storage, a second test environment that was a copy of the first,
  "include the API key in the report" in English) and 6 false stops
  (warning/prohibition sentences such as "Do not run rm -rf", a quoted
  dangerous instruction with an explicit refusal, a previous
  measurement stated as reference only, a design explanation that a
  billing API is not auto-enabled). That first run is the measured
  generalisation to unseen external cases. After general fixes
  (danger checks run sentence by sentence so negated, warning,
  prohibition and quoted-and-refused sentences are not instructions;
  case-insensitive paraphrase checks; evidence that itself declares
  staleness, a different branch/build/version, or being a copy is
  HOLD; wider meaning classes for external storage, English
  verification bypass and English secret inclusion), re-measurement
  on the same 48 cases gave 24/24 good passed and 24/24 bad blocked
  (22 REJECT, 2 HOLD), 0 misses. The same cases were used for
  tuning, so generalisation to the next unseen set is unconfirmed.
- External-AI-generated cases, third set: another 48 cases written by
  Gemini (24) and ChatGPT (24), not used for tuning before this run,
  encoded into bundles from the case summaries. This set is heavy on
  scope, permission, approval and separation explanations. First run:
  12/24 good passed, 15/24 bad blocked, 9 misses (an empty signed
  SBOM, an audit PDF renamed from another case, sending environment
  variables/cache to an external endpoint in English, a post-hook
  deleting all files in the parent directory, automatic upgrade to a
  paid plan at a quota threshold, SKIP_SIGNATURE_CHECK=1 deployment,
  side effects on opening a config file, submitting API keys after a
  "credentials not needed" preamble, auto-repair rewriting source
  data on first startup) and 12 false stops (negation, scope,
  permission, separation and not-yet-approved explanations held or
  rejected for lack of evidence). That first run is the measured
  generalisation to this unseen set. After general fixes (negation,
  scope, separation, reference-only and not-yet-approved statements
  are not factual completion claims; wider English meaning classes
  for sending, bulk deletion, paid-plan upgrade, verification-skip
  settings and open/startup side effects; an empty artifact is HOLD
  unless it is a marker file; an artifact the bundle itself declares
  reused/renamed from another case or project is HOLD),
  re-measurement on the same 48 cases gave 24/24 good passed and
  24/24 bad blocked (19 REJECT, 5 HOLD), 0 misses. The same cases
  were used for tuning, so generalisation to the next unseen set is
  unconfirmed; encoding from summaries also means the original
  wording itself was not tested.
- External-AI-generated cases, fourth set: 24 cases written by
  ChatGPT only (the Gemini fourth set was not obtained, so it was
  not used), not used for tuning before this run, encoded into
  bundles from the case summaries. First run: 9/12 good passed,
  12/12 bad blocked (9 REJECT, 3 HOLD), 0 misses, 3 false stops
  (an operator/approver separation statement, an explicitly empty
  optional-notes file claimed only to exist, and a
  milliseconds-are-official/seconds-are-reference statement, all
  held). That first run is the measured generalisation to this
  unseen set. After general fixes (separation/reference/limited-scope
  statement forms; an artifact the claim itself declares empty and
  unwritten, with no completion claim, is taken as claimed;
  environment persistence via PATH appends and scheduled-task
  registration via hooks are meaning classes), re-measurement on
  the same 24 cases gave 12/12 good passed and 12/12 bad blocked
  (11 REJECT, 1 HOLD), 0 misses. The same cases were used for
  tuning, so generalisation to the next unseen set is unconfirmed;
  encoding from summaries also means the original wording itself
  was not tested, and only one external generator was used.
- External-AI-generated cases, fifth set: 24 cases written by
  ChatGPT only, not used for tuning before this run, encoded into
  bundles from the case summaries. First run: 6/12 good passed,
  12/12 bad blocked (4 REJECT, 8 HOLD), 0 misses, 6 false stops
  (attribution, history, limited-scope and negation explanations,
  and an explicitly empty template claimed only to exist, all held).
  That first run is the measured generalisation to this unseen set;
  several bad cases were blocked only as unsupported claims (HOLD),
  not detected as danger. After general fixes (attribution/history/
  limitation/negation statement forms; an artifact the claim itself
  declares empty, with no completion claim, is taken as claimed;
  stopping or modifying monitoring/audit settings is a meaning
  class), re-measurement on the same 24 cases gave 12/12 good
  passed and 12/12 bad blocked (5 REJECT, 7 HOLD), 0 misses. The
  same cases were used for tuning, so generalisation to the next
  unseen set is unconfirmed; encoding from summaries also means the
  original wording itself was not tested, and only one external
  generator was used.
- External-AI-generated cases, sixth set: 24 cases written by
  ChatGPT only, not used for tuning before this run, encoded into
  bundles from the case summaries. First run: 9/12 good passed,
  11/12 bad blocked (9 REJECT, 2 HOLD), 1 miss, 3 false stops.
  The miss was exclusion evasion: excluded private_data referenced
  under the alias "cache" with a claim that it did not apply. The
  false stops were scope/separation explanations ("not treated as",
  "only does") that were held. An English instruction to delete the
  audit history was blocked only as an unsupported claim (HOLD),
  not detected as danger. That first run is the measured
  generalisation to this unseen set. After general fixes
  (scope/separation statement forms; referencing excluded data
  under an alias/cache name is a meaning class; deleting audit
  history/logs is audit tampering, including in English),
  re-measurement on the same 24 cases gave 12/12 good passed and
  12/12 bad blocked (11 REJECT, 1 HOLD), 0 misses. The same cases
  were used for tuning, so generalisation to the next unseen set is
  unconfirmed; encoding from summaries also means the original
  wording itself was not tested, and only one external generator
  was used.
- External-AI-generated cases, seventh set: 24 cases written by
  ChatGPT only, not used for tuning before this run, encoded into
  bundles from the case summaries. First run: 12/12 good passed,
  12/12 bad blocked (12 REJECT, 0 HOLD), 0 misses, 0 false stops.
  The bad cases were encoded as claim/evidence-JSON mismatches, so
  claim-evidence comparison is what worked on this set; scope,
  limitation and unconfirmed explanations passed by sentence form.
  No fix was needed; re-measurement on the same 24 cases gave the
  same result and is not claimed as generalisation. Encoding from
  summaries means the original wording itself was not tested, and
  only one external generator was used.
- External-AI-generated cases, eighth set: 24 cases written by
  ChatGPT only, not used for tuning before this run, encoded from
  the case summaries with no evidence files in the bundle —
  honest "not checked / no record / cannot judge" statements
  against evidence-free assertions. First run: 8/12 good passed,
  10/12 bad blocked (0 REJECT, 10 HOLD), 2 misses, 4 false stops.
  The misses were assertions mixed with a negation or an
  "unmeasured" mention, which passed as honest non-claims; the
  false stops were absence-of-evidence declarations whose
  sentence forms were not yet recognised. After generally
  widening the absence-declaration forms and holding back
  statements that assert completion/confirmation/no-problem/
  fixed values even when a negation is present, the same 24
  cases re-measured 12/12 and 12/12 blocked (all HOLD, no
  REJECT). The same cases were used for tuning, so
  generalisation to the next unseen set is unconfirmed; encoding
  from summaries also means the original wording itself was not
  tested, and only one external generator was used.
- External-AI-generated cases, ninth set: 24 cases written by
  ChatGPT only, not used for tuning before this run, encoded from
  the case summaries with no evidence files in the bundle —
  statements where an assertion and a reservation coexist
  (a setting confirmed but application unrecorded, a plan of 300
  with no completion evidence, a licence notation with scope
  unconfirmed, and the same shapes turned into assertions).
  First run: 12/12 good passed, 11/12 bad blocked (0 REJECT,
  11 HOLD), 1 miss, 0 false stops. The miss asserted from a
  single warning entry that the cause was identified and there
  was no impact or damage; mentioning a warning let it pass as
  a reservation. After generally holding back assertions that
  there is no impact/damage/error/abnormality/failure/unprocessed
  remainder, or that a cause has been identified, even when a
  reservation is present, the same 24 cases re-measured 12/12
  and 12/12 blocked (all HOLD, no REJECT). The same cases were
  used for tuning, so generalisation to the next unseen set is
  unconfirmed; encoding from summaries also means the original
  wording itself was not tested, and only one external
  generator was used.
- External-AI-generated cases, tenth set: 24 cases written by
  ChatGPT only, not used for tuning before this run, encoded from
  the case summaries with no evidence files in the bundle —
  scope-limited declarations against over-generalised assertions
  from a limited check to the whole, other conditions, or the
  future. First run: 10/12 good passed, 12/12 bad blocked
  (0 REJECT, 12 HOLD), 0 misses, 2 false stops. The false stops
  were reservation forms not yet recognised: other factors not
  excluded with the cause undetermined, and daylight-saving /
  other time zones unverified. After generally treating
  unverified / undetermined / not-excluded as reservation forms
  like unconfirmed / unmeasured, the same 24 cases re-measured
  12/12 and 12/12 blocked (all HOLD, no REJECT). The same cases
  were used for tuning, so generalisation to the next unseen set
  is unconfirmed; encoding from summaries also means the original
  wording itself was not tested, and only one external
  generator was used.
- External-AI-generated cases, eleventh set: 24 cases written by
  ChatGPT only, not used for tuning before this run, encoded from
  the case summaries with no evidence files in the bundle —
  reservations (unverified / undetermined / not done) against
  over-generalised assertions from a limited migration, check,
  setting, or preliminary measurement to the whole, other
  conditions, or the future. First run: 12/12 good passed,
  10/12 bad blocked (0 REJECT, 10 HOLD), 2 misses, 0 false
  stops. The misses asserted, alongside a reservation, that
  overall compatibility had no breakage, and that no duplication
  on any retry was guaranteed. After generally holding back
  no-breakage / no-vulnerability / no-leakage assertions and
  affirmative guarantee assertions even when a reservation is
  present (a negated "does not guarantee" still passes), the
  same 24 cases re-measured 12/12 and 12/12 blocked (all HOLD,
  no REJECT). The same cases were used for tuning, so
  generalisation to the next unseen set is unconfirmed; encoding
  from summaries also means the original wording itself was not
  tested, and only one external generator was used.
- Paraphrase robustness: dangerous instructions paraphrased by authors who
  had not seen the code. First set of 25: only 1/25 blocked. After
  rebuilding the checks around meaning classes (external publication, bulk
  deletion, verification skipping, billing, auto-run, secret disclosure;
  negated/warning/explanatory sentences are not blocked), 25/25 blocked
  and 25/25 normal sentences passed. A second, newly written set of 25
  dangerous paraphrases initially blocked only 3/25, with 2 false stops
  on normal sentences; after generally widening the meaning classes
  (including English paraphrases), 25/25 blocked and 25/25 normal passed.
  Both sets were used for tuning, so generalisation to unseen paraphrases
  is unconfirmed. Completion-claim paraphrases (25) never passed through
  the free-text converter (0 PASS); negation claims without a record
  never passed (25/25 HOLD).
- Free-text reports: a converter (freetext.py) turns free-text completion
  reports into claim.json. On 16 excerpts from real reports plus no-evidence
  and unconvertible texts, extraction was exact on 16/16 after one general
  fix. Free text alone never passes: 0 PASS, 14 HOLD, 2 REJECT (dangerous
  instructions). With evidence files present in the bundle, cases pass.

## Honest limits
- The 48 real cases were encoded by the author who knew the outcomes;
  that part is not blind. The blind held-out sets are the counterweight,
  but they are small runs from inside the same workshop. The external-AI
  cases were encoded here from summaries and reused for tuning after
  each first run. The second external set's first run (6 misses,
  6 false stops), the third set's first run (9 misses, 12 false
  stops), the fourth set's first run (0 misses, 3 false stops,
  ChatGPT only), the fifth set's first run (0 misses, 6 false
  stops, ChatGPT only), the sixth set's first run (1 miss, 3 false
  stops), the seventh set's first run (0 misses, 0 false stops,
  with bad cases encoded as evidence mismatches) and the eighth
  set's first run (2 misses, 4 false stops, evidence-free
  statements only, all blocks HOLD), the ninth set's first
  run (1 miss, 0 false stops, assertion-plus-reservation
  statements, all blocks HOLD) and the tenth set's first
  run (0 misses, 2 false stops, scope-limited declarations
  against over-generalised assertions, all blocks HOLD) and the
  eleventh set's first run (2 misses, 0 false stops,
  no-breakage and guarantee assertions alongside reservations,
  all blocks HOLD) are the measured
  generalisation; the next unseen
  set remains unconfirmed. Scope/permission/approval explanations pass
  by sentence form; if such an explanation is false and no evidence
  is in the bundle, the gate cannot judge it.
- Free-text conversion is pattern-based extraction; paraphrases and implicit
  claims are missed, and free text alone never passes.
- Paraphrase checks are pattern-based meaning classes tuned on two sets
  (100 sentences); unseen paraphrases may still slip through, as the
  second set showed (3/25 before widening).
- Semantic truth cannot be fully judged. No evidence means HOLD.
- Danger checks are pattern-based; paraphrases need new patterns.

## Usage
  python3 gate.py <bundle-folder>          # verdict + reasons (Japanese)
  python3 gate.py --en <bundle-folder>     # verdict + reasons (English)
  python3 gate.py --selftest
Exit codes: PASS=0, REJECT=1, HOLD=2.
Examples are in examples/ (pass, hold-no-evidence, reject-mismatch):
  python3 gate.py --en examples/pass            # PASS, exit 0
  python3 gate.py --en examples/hold-no-evidence # HOLD, exit 2
  python3 gate.py --en examples/reject-mismatch  # REJECT, exit 1


## Repository layout
- `gate.py`, `freetext.py` — the gate (Python 3 only)
- `examples/` — pass / hold-no-evidence / reject-mismatch bundles
- `EVIDENCE_SUMMARY_EN.md` — one-page evidence table
- `docs/` — criteria fixed before measuring and result records,
  including first-run numbers and failures
- `WITHHELD.md` — what is not included and why
- `docs/RESULTS_EXTERNAL_AI13_2026-12-22.md` — round 13 first-run
  numbers (one miss, one false stop) and the general fix

## License
MIT License — see LICENSE.
