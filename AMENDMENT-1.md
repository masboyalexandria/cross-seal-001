# Operation Cross Seal — Amendment 1 (2026-12-07)

Published by Mas Boy (masboyalexandria) before the designated Bitcoin block
979700 is mined, reconciling six pre-freeze protocol observations from
0XCON Cybersecurity's independent review (email 2026-12-07T05:25+08:00).
The original PARAMETERS.md and its OpenTimestamps proof are preserved
unchanged; this amendment supersedes the pinned schema/rules hashes for
the pre-outcome binding. Nothing has been anchored against the superseded
hashes yet (no pre-outcome object exists), so no commitment is invalidated.

## Hash transition

| Artifact | Superseded SHA-256 | Amended SHA-256 |
|---|---|---|
| `system-schema.json` | `32f2ede4e2dde298f2baff1cbf511a47ded6e885e1a48ba09ba261d9c9068ef0` | `b7d309960679e99f8f033e9c4904d60c8fc8ea074611c2beee253a439ebb6603` |
| `VERIFICATION-RULES.md` | `7e9222be6bd095ae3037652796d76d68dd356cb78e5625059d9b01757e525acc` | `effb2aaeb9fb8f18d3d4966e46fd420e11e15be9111687e7eba8b4a21bdc0032` |

Checker pin unchanged: Code Review Lite 1.1.0, commit
`5f2320643df6eadd3fed403a55f79da590db07d7`.

## Changes

1. **Sequencing** (rules §4): the input inventory is generated and sealed
   before pre-outcome anchoring; verdict evaluation is prohibited until
   both pre-outcome anchors are finalized at 6 confirmations.
2. **Root schema**: `oneOf` explicitly applies the pre-outcome or outcome
   subschema; an empty object no longer validates. The schema `$id` is now
   an absolute URI so `$defs` references resolve under standard
   Draft 2020-12 validators.
3. **Mandatory digests**: `findings_sha256` and `top_findings_sha256` are
   required in the verdict object.
4. **Strictness**: every integer carries `maximum: 9007199254740991`;
   `additionalProperties: false` on every committed object.
5. **Pinned detection semantics** (rules §3): secret/debug/marker patterns
   verbatim, placeholder suppression, scanning limits (1 MiB large-file
   threshold, 5 MiB read cap), walk order, catch/long-function/missing-test
   algorithms, findings ordering, and the exact `topFindings` construction
   — all transcribed from the pinned checker revision, including its
   path-based test-file behaviour, so an independent implementation needs
   no reference to checker internals.
6. **Deterministic generation** (rules §2.1): SHA-256 counter stream from
   the challenge seed; 6–10 files; eight pinned templates; flat tree;
   manifest sealed before evaluation. A reference generator
   (`reference-generator.py`) is published alongside for cross-checking;
   the rules text is normative.

## Verification performed before publication (2026-12-07)

- Schema: Draft 2020-12 validator — valid pre-outcome and outcome objects
  pass; empty object, missing either findings digest, undeclared
  properties (root, nested, and count keys), and an integer above
  2^53−1 are all rejected (9/9).
- Generator: two independent runs from the same dummy challenge_id
  produce byte-identical manifests; the pinned checker produces identical
  `lite.json` across runs.
- Independent recomputation: a from-the-rules-text reimplementation
  (separate codebase, written against §3 only) reproduces the pinned
  checker's counts, scanned totals, traffic light, every findings array,
  and `topFindings` exactly, across six dummy seeds exercising all eight
  templates (including empty catches, log-only catches, oversized files,
  long functions, credential-shaped strings, and test files).

## Anchoring

This file is anchored with OpenTimestamps (`AMENDMENT-1.md.ots`) alongside
the original `PARAMETERS.md.ots`. The pre-outcome object will bind the
amended schema/rules hashes above.
