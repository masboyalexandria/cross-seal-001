# CRL-CROSS-SEAL-001 — Verification Rules

Pinned rules for record **CRL-CROSS-SEAL-001** (Code Review Lite verdict over a
fresh synthetic challenge repository), under CROSSCHECK-1.0
(SPECIFICATION.md exact-byte SHA-256
`f57bc0d09af07386f53802f1ae74a279c335574248b29fe9f9bb03b532eaa1e7`).

Checker pin: **Code Review Lite 1.1.0**, repository
`https://github.com/masboyalexandria/code-review-lite`, revision
`5f2320643df6eadd3fed403a55f79da590db07d7`, entrypoint `lite.mjs`
(zero-dependency, Node ≥ 22). The reviewer reproduces the verdict with an
independent implementation of §3, not by running this checker.

## 1. Inputs

- The challenge input is a synthetic source repository generated after the
  challenge_id is fixed (§2). It contains only synthetic code written for
  this experiment; no production code, no credentials, no third-party
  confidential material.
- Input inventory: every regular file under `inputs/` is listed in the input
  manifest (relative path, byte length, SHA-256), ASCII-sorted, under the
  manifest rules of SPECIFICATION.md (reject duplicates, case-fold
  collisions, absolute/backslash/dot components, links, nonregular files,
  Windows reserved names, trailing dots).
- File selection for scanning (checker behaviour, to be reproduced):
  - Walk the target tree recursively. Skip dependency directories
    (`node_modules`, `vendor`, `.git`, build output) and vendored submodules
    (directories containing their own `.git`); skipped vendored paths are
    recorded.
  - A file is read only if its size is at most the read cap; larger files are
    recorded as read errors (`skipped: <size> bytes exceeds read cap`) and
    counted in `largeFiles` when above 1 MB.
  - Unreadable files are recorded in `readErrors` with the OS error message;
    they never abort the run.
  - `scanned.files` counts files actually read; `scanned.totalLines` counts
    lines across read files.

## 2. Challenge selection (proposed parameters, for mutual agreement)

- Source: a future Bitcoin mainnet block, height **979700** (tip observed
  979037 at 2026-12-06T17:41:51Z; expected ≈ 2026-12-11).
- Hash encoding: the block hash as 64-character lowercase hex in display
  (big-endian) order, as returned by a public block explorer / full node.
- Confirmation requirement: the block must have **6 confirmations** before
  the challenge is treated as fixed.
- Derivation: `challenge_id` = first 32 hex characters of
  SHA-256( UTF-8 bytes of `block_hash_hex + "|CROSS-SEAL-001"` ).
- Reorganization handling: if the block at height 979700 is orphaned before
  reaching 6 confirmations, the replacement block at the same height is
  used; the orphan event (orphaned hash, replacement hash, observed UTC) is
  recorded in the pre-outcome package. Once 6 confirmations are reached, the
  challenge is final.
- No regeneration: neither party may regenerate, substitute, or selectively
  replace the challenge after observing its outcome or the verdict it leads
  to. Any deviation is recorded as a finding, not silently retried.

## 3. Deterministic decision algorithm (verdict)

The verdict is the traffic light computed from nine counts. A reviewer
implementing these rules independently over the same input bytes must obtain
identical counts and the identical light.

Counts (all integers ≥ 0):

1. `secrets` — lines matching a secret pattern (API-key/token/password
   assignment shapes enumerated in the pinned checker; values are never
   emitted, only file + line + pattern type).
2. `emptyCatches` — catch blocks that are truly empty: no statement, no
   comment, no log call (severity red).
3. `swallowingCatches` — catch blocks whose body only logs or carries only
   a comment (severity yellow).
4. `debugLeftovers` — debug statements (`console.log`-family, `debugger`,
   `print(` debug forms per the pinned pattern list) in code files; test
   files excluded.
5. `todos` — TODO/FIXME markers.
6. `oversizedFiles` — read files with more than 500 lines.
7. `longFunctions` — functions spanning more than 60 lines.
8. `missingTests` — source files without a test sibling (same basename with
   a test suffix, or a file under a test directory).
9. `largeFiles` — files above 1 MB.

Decision:

- **red** if `secrets > 0` OR `emptyCatches > 0`.
- Else **yellow** if any of: `scanned.files == 0`, `swallowingCatches > 0`,
  `debugLeftovers > 0`, `todos > 0`, `oversizedFiles > 0`,
  `longFunctions > 0`, `missingTests > 0`, `largeFiles > 0`.
- Else **green**.

Ordering / tie-breaks:

- Findings within each category are ordered by relative path (byte-wise
  ascending), then line number ascending.
- `topFindings` is capped at 15 entries, red triggers first (secrets, then
  empty catches), then yellow categories in the order: oversized files,
  long functions, large files, debug leftovers (grouped by file, count
  descending, then path), TODO markers (grouped by file, count descending,
  then path), missing tests (single summary entry, first 5 paths).
- The sealed verdict binds `topFindings` and the full `findings` object by
  SHA-256 over their RFC 8785 JCS bytes, so ordering differences are
  detectable rather than normalized away.

Malformed / missing input handling:

- Zero scannable files → verdict yellow with the explicit
  "no files scanned" finding; never green.
- Binary or undecodable files are treated as read errors, counted, and
  excluded from line-based checks.
- A missing `inputs/` directory aborts the run before any verdict; the
  abort is recorded, no outcome object is produced.

## 4. Anchoring and sequencing

- Anchoring: OpenTimestamps primary; public commitment envelopes published
  in mutually observable repositories as the second witness.
- An anchor is **finalized** only with a verified Bitcoin attestation at
  **6 confirmations**. Pending timestamp receipts are classified explicitly
  as pending and never presented as finalized.
- Sequence per ANCHORING.md: pin schema + rules + checker → fix challenge
  (§2) → commit and anchor pre-outcome objects independently → confirm both
  anchors → generate challenge inputs and evaluate → commit and anchor
  outcome commitments (outcome digest + pre-outcome digest) → confirm both
  → exchange approved artifacts → reciprocal recomputation → reviewer
  results sealed and anchored before sharing → reveal once both anchors are
  confirmed → disagreements recorded unchanged.
- Public commitment envelopes publish only: protocol, stage, record_id,
  SHA-256, "RFC8785-JCS", commitment digest, linked prior digest. Nonces
  and sealed objects are never published before reveal.

## 5. Negative tests (on copies only)

In addition to the SPECIFICATION.md list, both parties run:

- **Archive-level manifest replacement**: rebuild the archive with altered
  evidence and a freshly computed, internally consistent manifest; the
  reconstruction must fail against the original trusted commitment.
- Mutate one committed verdict field (e.g. one count) → digest mismatch.
- Change one input byte → input_manifest_sha256 mismatch.
- Reorder object properties → canonical digest unchanged (must pass).
- Duplicate a JSON key → rejected before hashing.
- Omit one input file / add one unexpected file → inventory mismatch.
- Present a pending OpenTimestamps receipt as finalized → rejected by the
  6-confirmation rule.
- Present an anchor for the wrong stage or record_id → rejected.

## 6. Scope limits

- Artifact-only recomputation from disclosed bytes plus these pinned rules.
  A matching verdict proves the pinned rules were applied to the pinned
  inputs; it makes no claim about code quality beyond the nine counts, and
  no real-world enforcement claim follows from matching digests.
- Synthetic inputs only. No result from this record may be presented as a
  production audit of any real codebase.
- Publication only with mutual written authorization, after both reviewer
  results are revealed.
