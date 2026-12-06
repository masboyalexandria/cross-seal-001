# Operation Cross Seal — CROSS-SEAL-001 Finalized Challenge Parameters

Published by Mas Boy (masboyalexandria) on 2026-12-07, ahead of the designated
Bitcoin block, as one side of a mutual pre-publication agreement with
0XCON Cybersecurity (Matthew Brace).

## Challenge parameters

- Designated Bitcoin block height: **979700**
- Hash encoding: lowercase hex of the block hash, as published by the chain
- Challenge derivation: `challenge_id` = first 32 hex characters of
  SHA-256(block_hash_hex + "|CROSS-SEAL-001")
- Finalization: the block hash is treated as final after **6 confirmations**
- Orphan/reorganization rule: if a reorganization replaces the block at height
  979700 after finalization, the exercise is suspended and the incident is
  documented; the challenge is not regenerated
- No regeneration: once the outcome block is mined, parameters are never
  regenerated to change the outcome

## Pinned artifacts (this side)

- `system-schema.json` — SHA-256
  `32f2ede4e2dde298f2baff1cbf511a47ded6e885e1a48ba09ba261d9c9068ef0`
- `VERIFICATION-RULES.md` — SHA-256
  `7e9222be6bd095ae3037652796d76d68dd356cb78e5625059d9b01757e525acc`
- Checker: Code Review Lite 1.1.0, commit
  `5f2320643df6eadd3fed403a55f79da590db07d7`
  (https://github.com/masboyalexandria/code-review-lite)

## Staged timeline (each stage conditional on verification of the preceding)

1. Parameter publication — before block 979700 is mined (target 9–10 Dec 2026)
2. Pre-outcome anchors
3. Outcome commitments
4. Reveal and independent recomputation

## Status at publication

- Parameters agreed in principle by both parties (0XCON email 2026-12-06).
- Counterparty verification of the pinned schema and rules against the
  declared SHA-256 hashes: pending.
- Counterparty schema/rules publication: pending (subject to their
  disclosure authorization).
- Chain tip at preparation: height 979041 (2026-12-06T18:16Z), so block
  979700 is expected around 2026-12-11.

This document is anchored with OpenTimestamps; the proof file
`PARAMETERS.md.ots` is published alongside it.
