# CROSS-SEAL-001 — Amendment 2 (2026-12-07)

Recorded before the designated challenge block (Bitcoin 979700) is mined and
before mutual protocol acceptance. No pre-outcome object has been created or
anchored against the Amendment 1 hashes, so no commitment is invalidated; the
pre-outcome object will bind the Amendment 2 hashes below. PARAMETERS.md, its
OpenTimestamps proof, and AMENDMENT-1.md with its proof are preserved
unchanged.

## Finding (Matthew Brace, 0XCON, independent intake 2026-12-07)

Independent intake confirmed both Amendment 1 SHA-256 commitments and all
seven artifact Git blob identifiers. Schema testing with Python jsonschema
4.26.0 (23 synthetic cases, 21 passed) exposed a regex portability gap:
digest and challenge_id values containing a trailing newline were accepted,
because some regex engines let `$` match before a final newline. Documented
by the reviewer as a low-severity supplemental finding before mutual
protocol acceptance. The finding was reproduced locally against the
Amendment 1 schema before this amendment was written.

## Change

Explicit length constraints added alongside the hex patterns, so rejection
no longer depends on regex-engine newline semantics:

- `$defs.digest64` (all digests and nonces): `minLength: 64`,
  `maxLength: 64` added to `^[0-9a-f]{64}$`.
- `challenge_id`: `minLength: 32`, `maxLength: 32` added to
  `^[0-9a-f]{32}$`.

VERIFICATION-RULES.md gains the two corresponding schema negatives and its
title moves to Amendment 2; no other rule text changes. The checker pin
(Code Review Lite 1.1.0 @ 5f2320643df6eadd3fed403a55f79da590db07d7) is
unchanged.

## Hash transition

- system-schema.json: b7d309960679e99f8f033e9c4904d60c8fc8ea074611c2beee253a439ebb6603
  -> 0c118ca871122e1fc1117faf74f4bc23122313623b314a7f292d599dd92d91ff
- VERIFICATION-RULES.md: effb2aaeb9fb8f18d3d4966e46fd420e11e15be9111687e7eba8b4a21bdc0032
  -> f102137f67d37030b7f77c88476a9ebef5dc3dd516fe437280417a6b07372b07

## Verification performed before publication

Python jsonschema (Draft 2020-12), 10 cases against the amended schema:
valid pre-outcome and outcome objects pass; empty object, missing
findings_sha256, missing top_findings_sha256, undeclared property, unsafe
integer (2^53), 63-char digest, digest with trailing newline, and
challenge_id with trailing newline are all rejected. The two newline cases
were confirmed accepted by the Amendment 1 schema in the same run, matching
the reviewer's report.

## Freeze

This is the final pre-acceptance amendment. After mutual protocol
acceptance, any change to the schema, the rules, or the pinned checker
revision creates a new experiment ID and new anchors, per SPECIFICATION.md.
