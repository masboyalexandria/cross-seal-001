# CROSS-SEAL-001 — Pre-outcome commitment envelope (CRL-CROSS-SEAL-001)

- protocol: CROSSCHECK-1.0
- stage: PRE_OUTCOME
- record_id: CRL-CROSS-SEAL-001
- digest algorithm: SHA-256
- canonicalization: RFC8785-JCS
- commitment digest: 528b00d4c840e99d06cdbd72852229f29df3e34a71cb90714dc449e6d5f1eb41
- challenge_id: 4adef1175c920261a5cbbda3ab13bd0e
- linked prior digest: none (first stage)

This envelope publishes only the commitment digest. The sealed pre-outcome
object and its nonce remain private until the agreed reveal. Verdict
evaluation is prohibited until both parties' pre-outcome anchors are
finalized at 6 Bitcoin confirmations (VERIFICATION-RULES.md Amendment 2, §4).
Anchored with OpenTimestamps; proof file PRE-OUTCOME-ENVELOPE.md.ots is
published alongside this envelope.
