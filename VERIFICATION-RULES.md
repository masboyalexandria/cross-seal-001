# CRL-CROSS-SEAL-001 — Verification Rules (Amendment 2)

Pinned rules for record **CRL-CROSS-SEAL-001** (Code Review Lite verdict over a
fresh synthetic challenge repository), under CROSSCHECK-1.0
(SPECIFICATION.md exact-byte SHA-256
`f57bc0d09af07386f53802f1ae74a279c335574248b29fe9f9bb03b532eaa1e7`).

Checker pin: **Code Review Lite 1.1.0**, repository
`https://github.com/masboyalexandria/code-review-lite`, revision
`5f2320643df6eadd3fed403a55f79da590db07d7`, entrypoint `lite.mjs`
(zero-dependency, Node ≥ 22). The reviewer reproduces the verdict with an
independent implementation of §3, not by running this checker.

**Amendment 1 (2026-12-07, before the designated block is mined)** reconciles
six pre-freeze observations from the counterparty's independent review:
(1) sequencing — input inventory is generated and sealed *before*
pre-outcome anchoring, and verdict evaluation is prohibited until both
anchors are finalized (§4); (2) the root schema explicitly applies the
pre-outcome/outcome subschemas, so an empty object no longer validates;
(3) `findings_sha256` and `top_findings_sha256` are mandatory;
(4) safe-integer maxima are enforced and undeclared properties are rejected
in every committed object; (5) detection patterns, scanning limits and
ordering rules are pinned verbatim in §3 instead of being referenced
indirectly through the checker; (6) the deterministic procedure mapping the
Bitcoin challenge seed to synthetic input files is pinned in §2.1. The
originally pinned schema/rules and their hashes are preserved in git
history and in AMENDMENT-1.md; the pre-outcome object binds the amended
hashes.

## 1. Inputs

- The challenge input is a synthetic source repository generated
  deterministically from the fixed challenge_id by the procedure in §2.1.
  It contains only synthetic code produced by that procedure; no production
  code, no credentials, no third-party confidential material. (Template T1
  embeds a synthetic, non-functional credential-shaped string by design;
  it is generated from the challenge stream, is not a real credential, and
  the checker redacts values in all output.)
- Input inventory: every regular file under `inputs/` is listed in the input
  manifest (relative path, byte length, SHA-256), ASCII-sorted, under the
  manifest rules of SPECIFICATION.md (reject duplicates, case-fold
  collisions, absolute/backslash/dot components, links, nonregular files,
  Windows reserved names, trailing dots).
- The generated tree is flat: all files sit directly under `inputs/`, names
  match `mod<idx>_<8 lowercase hex>.js` (template T7: `... .test.js`), so
  walk order and relative paths are unambiguous. Relative paths in findings
  use `/` separators relative to the `inputs/` root.
- Pinned invocation (for the producing side; the reviewer implements §3
  independently): `node lite.mjs inputs --out <out-dir>`, single target,
  on a POSIX filesystem. The verdict binds the `findings` object and the
  `topFindings` array of the emitted `lite.json` by SHA-256 over their
  RFC 8785 JCS bytes. The `findings` object has exactly these keys, in the
  checker's emission: `secrets`, `debugLeftovers`, `todos`,
  `oversizedFiles`, `longFunctions`, `emptyCatches`, `missingTests`,
  `largeFiles`, `readErrors`.

## 2. Challenge selection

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
  recorded in the pre-outcome package. If a reorganization replaces the
  block after 6 confirmations, the exercise is suspended and documented;
  the challenge is not regenerated.
- No regeneration: neither party may regenerate, substitute, or selectively
  replace the challenge after observing its outcome or the verdict it leads
  to. Any deviation is recorded as a finding, not silently retried.

### 2.1 Deterministic input generation (seed → synthetic files)

Both parties implement this procedure independently; identical inputs are
required, and any divergence is a finding, not a retry.

- Let `seed` be the 16 bytes decoded from the 32-hex `challenge_id`.
- Byte stream `S` = concatenation, for counter `i = 0, 1, 2, ...`, of
  SHA-256( `seed` || uint32-big-endian(i) ). Bytes are drawn sequentially
  from `S`; "draw n bytes" means take the next n bytes in order.
- File count: draw 1 byte `b`; `nFiles = 6 + (b mod 5)` (6–10 files).
- For each file index `idx` from 0 to `nFiles-1`, in order:
  - Draw 1 byte `t`; template = `t mod 8` (T0–T7 below).
  - Draw 4 bytes; `h` = lowercase hex of those bytes (8 chars).
  - File name: `mod<idx>_<h>.js`, except T7: `mod<idx>_<h>.test.js`
    (`<idx>` decimal, no padding).
  - Draw template parameters as specified per template, then emit the
    file content exactly (UTF-8, LF line endings, one trailing LF).
- Templates (`<h>` as above; `n` = next drawn byte mod 100; `k` = next
  drawn byte mod 10):

  - **T0 clean module** (draw: n):
    ```
    export function f_<h>(x) {
      return x + <n>;
    }
    ```
  - **T1 credential-shaped string** (draw: 12 bytes → `s` = 24 lowercase
    hex chars):
    ```
    const api_key = "sk-<s>";
    export const keyLength = api_key.length;
    ```
  - **T2 truly empty catch** (draw: none):
    ```
    export function load_<h>() {
      try {
        return JSON.parse("{}");
      } catch (e) {}
    }
    ```
  - **T3 log-only catch** (draw: none):
    ```
    export function save_<h>(v) {
      try {
        return JSON.stringify(v);
      } catch (e) {
        console.log("save failed");
      }
    }
    ```
  - **T4 debug + marker** (draw: k):
    ```
    export function trace_<h>() {
      console.log("trace <k>");
      // TODO: refine trace <k>
      return <k>;
    }
    ```
  - **T5 long function** (draw: n): first line
    `export function compute_<h>(a) {`, then 70 lines of
    `  a += <n>;` (same n on every line), then `  return a;`, then `}`.
  - **T6 oversized file** (draw: none): 510 lines, line `i` (1-based)
    exactly `// filler line <i>`.
  - **T7 test file with debug output** (draw: k):
    ```
    import assert from "node:assert";
    console.log("test <k>");
    assert.equal(1 + 1, 2);
    ```
- No other files are created. In particular there is no README, no
  `.git`, and no subdirectory. File sizes are bounded (largest ≈ 10 KiB),
  so the §3 read cap is never triggered by generated inputs.
- After generation, the input manifest (§1) is computed and sealed into
  the pre-outcome object **before** any verdict evaluation (§4).

## 3. Deterministic decision algorithm (verdict)

The verdict is the traffic light computed from nine counts. A reviewer
implementing these rules independently over the same input bytes must
obtain identical counts, identical findings (hence identical digests), and
the identical light. All patterns below are pinned verbatim from the
checker at the pinned revision; regex semantics are JavaScript (ECMA-262)
unless stated. Matching is per line unless stated; lines are obtained by
splitting file content on `\n` (a trailing newline therefore yields a
final empty line, which counts in `totalLines`).

### 3.1 File selection and scanning limits

- Walk the target tree recursively. Directory entries are processed in
  ascending name order (localeCompare); the collected file list is then
  sorted ascending by full path string (UTF-16 code-unit order). For the
  flat generated tree this equals ascending file-name order.
- Skip directories named: `node_modules`, `.git`, `dist`, `build`, `out`,
  `target`, `.next`, `coverage`, `vendor`, `__pycache__`, `.venv`,
  `forge-std`, `openzeppelin-contracts`, `third_party`. Skip (and record
  as vendored) any non-root directory containing its own `.git`, and any
  `lib/` directory whose parent contains `foundry.toml`. (None of these
  occur in generated inputs; they are pinned for completeness.)
- Code extensions: `.js .mjs .cjs .jsx .ts .tsx .py .rb .go .rs .java
  .php .cs .swift .kt .sh .bash .sol`. Text extensions: code extensions
  plus `.json .yml .yaml .toml .env .ini .cfg .md .txt .html .css`, or a
  basename starting with `.env`. Extension matching is case-sensitive on
  the final dot segment.
- A file larger than 1,048,576 bytes (1 MiB) is recorded in `largeFiles`
  (any extension, before the text test).
- A text file larger than 5,242,880 bytes (5 MiB) is not read; a
  `readErrors` entry `skipped: <size> bytes exceeds read cap` is recorded.
  Unreadable files record the OS error message in `readErrors` and never
  abort the run; for this experiment any `readErrors` entry other than
  the deterministic cap message invalidates the run (recorded as a
  finding; no outcome object is produced), because OS messages are not
  reproducible across environments.
- `scanned.files` counts files actually read; `scanned.totalLines` is the
  sum over read files of (number of `\n`-split segments).

### 3.2 Per-line patterns

Secret patterns (a line may match several; each match appends one finding
`{file, line, type}` in pattern-list order; matched values are never
emitted):

1. `AWS access key id`: `\bAKIA[0-9A-Z]{16}\b`
2. `GitHub token`: `\bgh[pousr]_[A-Za-z0-9]{30,}\b`
3. `GitHub fine-grained token`: `\bgithub_pat_[A-Za-z0-9_]{30,}\b`
4. `Slack token`: `\bxox[baprs]-[A-Za-z0-9-]{10,}\b`
5. `Stripe live secret key`: `\bsk_live_[A-Za-z0-9]{16,}\b`
6. `Stripe test secret key`: `\bsk_test_[A-Za-z0-9]{16,}\b`
7. `OpenAI-style API key`: `\bsk-[A-Za-z0-9_-]{20,}\b`
8. `Google API key`: `\bAIza[0-9A-Za-z_-]{35}\b`
9. `JWT`: `\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\b`
10. `private key block`: `-----BEGIN (?:RSA |EC |OPENSSH |PGP )?PRIVATE KEY-----`
11. `generic credential assignment` (case-insensitive, capture group 1 =
    value): `\b(?:api[_-]?key|secret|password|passwd|auth[_-]?token|access[_-]?token)\b\s*[:=]\s*["'`]([^"'`\s]{8,})["'`]`

For pattern 11 only, a match is suppressed when the captured value matches
(case-insensitive) `^(x+|\*+|your[-_ ]?|example|placeholder|changeme|todo|test|dummy|fake|sample|redacted|<.*>|\$\{|process\.env|os\.environ|env\()`,
or starts with `${`, or consists of a single repeated character
(`^(.)\1+$`).

Debug patterns (code-extension files only; test files excluded per §3.3;
`.s.sol` files excluded; finding `{file, line, type}`):

1. `console.log`: `\bconsole\.(log|debug|trace)\s*\(`
2. `debugger statement`: `^\s*debugger\s*;?`
3. `print debugging`: `\bprint\s*\(` — counted only in `.py` files.

Marker pattern (all read files): `\b(TODO|FIXME|XXX|HACK)\b` — one finding
per line (first match), `{file, line, kind}` with kind = matched word.

### 3.3 Structural checks

- **Test-file test** (applied to the file path as walked): a file is a
  test file iff its path matches `(^|\.)(test|spec)\.[^.]+$`, or
  `(_test|_spec)\.[^.]+$`, or `^test_`, or contains `__tests__`, or ends
  with `.t.sol`. (Pinned as-is from the checker, including the path-based
  `^test_` behaviour.)
- **Source file**: code extension, not a test file, not ending `.s.sol`.
- **Oversized files**: read code-extension files with more than 500 lines
  → `{file, lines}`.
- **Long functions**: only for extensions `.js .mjs .cjs .jsx .ts .tsx
  .go .rs .java .php .cs .swift .kt .sol`. A line starts a candidate when
  it matches `\b(function\s+\w+|=>\s*\{|func\s+\w+|fn\s+\w+|def\s+\w+\s*\(.*\)\s*\{|\w+\s*\([^)]*\)\s*\{)`,
  contains `{`, and does not match `^\s*(if|for|while|switch|catch|else)\b`.
  From the candidate line, scan forward counting `{`/`}` characters
  (every character, including inside strings/comments) until depth
  returns to ≤ 0 after having started; length = lines spanned. If length
  > 60, record `{file, line, name, lines}` (name from
  `(?:function|func|fn|def)\s+(\w+)`, else `(\w+)\s*[:=]\s*(?:async\s*)?\( `,
  else `(\w+)\s*\(`, else `(anonymous)`) and resume scanning after the
  closing line; otherwise resume at the next line.
- **Catch blocks** (all read files): over the full file text (lines joined
  with `\n`), find non-overlapping matches of
  `\bcatch\s*(?:\([^)]*\))?\s*\{([\s\S]*?)\}` (non-greedy to the first
  `}`). Let rawBody be group 1; body = rawBody with `//...` line comments
  and `/*...*/` block comments removed, trimmed. Line = 1 + number of
  `\n` before the match start.
  - If body is `` or `;`: severity **red** (`empty catch block`) when
    rawBody trimmed is `` or `;`, else severity **yellow** (comment-only).
  - Else if body matches `^console\.(log|error|warn)\s*\([^)]*\)\s*;?$`:
    severity **yellow** (log-only).
  - Otherwise no finding.
  Additionally, matches of `^\s*except[^\n]*:\s*\n(\s+)(pass|continue|\.\.\.)\s*$`
  (multiline) are severity **red**. Findings: `{file, line, kind,
  severity}` with kind exactly `empty catch block`, `catch block with
  comment only (documented fallback, error still swallowed)`, `catch block
  that only logs and swallows the error`, or `bare except/pass swallowing
  errors (python)`.
- **Missing tests**: for each source file not under a `test`, `tests`, or
  `__tests__` path segment: it is tested iff any of these sibling
  candidates exists — `<base>.test<ext>`, `<base>.spec<ext>`,
  `<base>_test<ext>`, `test_<base><ext>`, `<base>.t<ext>`,
  `__tests__/<base>.test<ext>`, `__tests__/<base><ext>`,
  `../tests/<base>.test<ext>`, `../tests/test_<base><ext>`,
  `../test/<base>.test<ext>`, `../test/<base>.t<ext>` — or a test file in
  the same directory, `__tests__/`, `../tests/`, or `../test/` has a test
  base name (name stripped of `.(test|spec|t).<ext>`, `(_test|_spec).<ext>`,
  leading `test_`, and final extension) of length ≥ 3 that is a prefix of
  the source base name or has the source base name as a prefix. Untested
  source files → `{file}` in walk order.

### 3.4 Counts, decision, ordering

Counts: `secrets` = |secrets|; `emptyCatches` = red catch findings;
`swallowingCatches` = yellow catch findings; `debugLeftovers`, `todos`,
`oversizedFiles`, `longFunctions`, `missingTests`, `largeFiles` = array
lengths.

Decision:

- **red** if `secrets > 0` OR `emptyCatches > 0`.
- Else **yellow** if any of: `scanned.files == 0`, `swallowingCatches > 0`,
  `debugLeftovers > 0`, `todos > 0`, `oversizedFiles > 0`,
  `longFunctions > 0`, `missingTests > 0`, `largeFiles > 0`.
- Else **green**.

Ordering (findings arrays): files in §3.1 walk order; within a file, line
ascending; secret findings on one line in §3.2 pattern order; catch
findings in match order (brace catches first, then python excepts);
long-function findings in scan order.

`topFindings` construction (entries `{severity, text}`, capped at 15 after
construction):

1. If `scanned.files == 0`: `{yellow, "No files were scanned — check the
   path (unscanned code is not clean code)"}`.
2. Per secret finding (array order): `{red, "Possible <type> at
   <file>:<line> (value redacted — rotate it if real)"}`.
3. Per red catch finding: `{red, "<kind> at <file>:<line> — errors
   disappear silently"}`.
4. Per yellow catch finding: `{yellow, "<kind> at <file>:<line> — consider
   a log line so failures leave a trace"}`.
5. Per oversized file: `{yellow, "Oversized file <file> (<lines> lines)"}`.
6. Per long function: `{yellow, "Long function <name>() at <file>:<line>
   (<lines> lines)"}`.
7. Per large file: `{yellow, "Large file <file> (<MB> MB) — check it
   belongs in the repo"}` with MB = bytes/1048576 rounded to 1 decimal
   (JavaScript `toFixed(1)`).
8. Debug leftovers grouped by file, groups ordered by count descending
   (stable: ties keep first-seen order): `{yellow, "<n> debug leftover(s)
   in <file> (first at line <firstLine>)"}`.
9. Markers grouped by file, same ordering: `{yellow, "<n> TODO/FIXME
   marker(s) in <file> (first at line <firstLine>)"}`.
10. If `missingTests > 0`: `{yellow, "<n> source file(s) without a test
    sibling: <first 5 files joined by ', '><', …' if n > 5>"}`.

Malformed / missing input handling:

- Zero scannable files → verdict yellow with the explicit
  "no files scanned" finding; never green.
- Binary or undecodable files are treated as read errors, counted, and
  excluded from line-based checks (see the invalidation rule in §3.1).
- A missing `inputs/` directory aborts the run before any verdict; the
  abort is recorded, no outcome object is produced.

## 4. Anchoring and sequencing

- Anchoring: OpenTimestamps primary; public commitment envelopes published
  in mutually observable repositories as the second witness.
- An anchor is **finalized** only with a verified Bitcoin attestation at
  **6 confirmations**. Pending timestamp receipts are classified explicitly
  as pending and never presented as finalized.
- Sequence (Amendment 1 — input sealing precedes pre-outcome anchoring;
  evaluation follows anchor finalization):
  1. Pin schema + rules + checker (this amendment).
  2. Fix the challenge (§2: block 979700 at 6 confirmations →
     challenge_id).
  3. Generate the challenge inputs by §2.1 and compute the input manifest;
     the inventory is sealed at this point.
  4. Commit and anchor the pre-outcome objects independently (each binds
     challenge_id, schema/rules hashes, checker pin, input manifest
     digest, nonce).
  5. Confirm both pre-outcome anchors finalized (6 confirmations).
     **Verdict evaluation is prohibited before this step completes.**
  6. Evaluate the verdict over the sealed inputs (§3).
  7. Commit and anchor outcome commitments (outcome digest + pre-outcome
     digest); confirm both.
  8. Exchange approved artifacts; reciprocal recomputation (inputs from
     §2.1, manifest, verdict from §3, digests).
  9. Reviewer results sealed and anchored before sharing; reveal once
     both anchors are confirmed; disagreements recorded unchanged.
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
- Schema negatives (Amendment 1): empty object `{}` → rejected; outcome
  object missing `findings_sha256` or `top_findings_sha256` → rejected;
  any undeclared property in a committed object → rejected; any count
  above 9007199254740991 → rejected.
- Schema negatives (Amendment 2): a digest or nonce of 64 hex chars plus a
  trailing newline → rejected (length constraint, engine-independent); a
  challenge_id of 32 hex chars plus a trailing newline → rejected.
- Generator negative (Amendment 1): regenerate inputs from a different
  challenge_id → manifest mismatch against the sealed inventory.

## 6. Scope limits

- Artifact-only recomputation from disclosed bytes plus these pinned rules.
  A matching verdict proves the pinned rules were applied to the pinned
  inputs; it makes no claim about code quality beyond the nine counts, and
  no real-world enforcement claim follows from matching digests.
- Synthetic inputs only. No result from this record may be presented as a
  production audit of any real codebase.
- Publication only with mutual written authorization, after both reviewer
  results are revealed.
