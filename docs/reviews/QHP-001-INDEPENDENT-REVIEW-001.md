# QHP-001 Independent Technical Review 001

**Review date:** 2026-12-27  
**Reviewed baseline:** `main` at commit `248e922515ad2c6c42709277ce711b8d2e5e0865`  
**Specification:** QHP-001 v0.1.0  
**Review type:** Architecture, specification, schema and test-harness review  
**Disposition:** `PROPOSED — NOT IMPLEMENTATION-READY`

## 1. Executive finding

QHP-001 establishes a sound high-level separation between transport authentication, identity, session negotiation, research exchange, authorization, human approval, execution and audit. Its evidence model also correctly prevents a successful handshake from upgrading the scientific status of an exchanged claim.

However, the current specification is not sufficiently precise to support secure, interoperable implementations. The capability schema and reference model leave important authorization and cryptographic checks outside the implementation, while the conformance suite is primarily a test plan rather than evidence of protocol conformance.

**Conclusion:** retain QHP-001 as an architectural proposal. Do not describe the repository as a secure, conformant or production-ready protocol. The passing GitHub Actions workflow verifies the current schema and test-only reference-model cases; it is not a cryptographic security test.

## 2. Scope and evidence reviewed

Reviewed repository artefacts:
- `README.md`
- `docs/QHP-001.md`
- `docs/THREAT-MODEL.md`
- `docs/EVIDENCE-MODEL.md`
- `docs/REFERENCE-HARNESS.md`
- `schemas/capability.schema.json`
- `reference/qhp_reference.py`
- `tests/test_capability_schema.py`
- `tests/test_two_peer_reference.py`
- `tests/CONFORMANCE.md`
- `.github/workflows/qhp-tests.yml`

This was a source-level design review, not penetration testing, formal verification, cryptographic review, deployment assessment or independent interoperability testing.

## 3. Strengths to preserve

1. **Authority separation:** authentication, authorization, approval, execution and audit are distinct stages.
2. **Independent executor enforcement:** model output must not grant authority; the executor is expected to re-check authorization.
3. **Conventional cryptographic foundations:** TLS 1.3 and standardized post-quantum algorithms are proposed rather than a custom cryptographic primitive.
4. **Research integrity:** evidence class, modality, derivation, benchmark outcome and implementation status remain orthogonal.
5. **History preservation:** contradictory evidence and classification changes are intended to remain attributable and versioned.
6. **Honest implementation status:** repository documentation explicitly states that the reference harness is not a cryptographic or network implementation.

## 4. Findings and priorities

### QHP-R001 — Capability scope is underspecified
**Priority:** P0 — release blocker

The schema permits arbitrary scope properties and accepts an empty scope. Implementations could interpret the same capability differently, creating authorization ambiguity.

Required work:
- Define a normative scope schema and semantics.
- Require explicit non-empty permitted operations.
- Define resource matching, field boundaries and wildcard behavior.
- Reject unknown scope properties unless explicitly versioned.
- Define whether scopes are intersected, narrowed or extended during delegation.

Acceptance criteria:
- Empty scope is rejected.
- Unknown scope fields are rejected.
- Positive and negative fixtures cover operation, resource and field boundaries.
- Two independent validators produce identical authorization decisions for the same fixtures.

### QHP-R002 — Capability grant authenticity and issuer trust are not enforced
**Priority:** P0 — release blocker

The schema describes issuer and signature fields but does not require them. The reference model explicitly does not validate issuer trust or capability signatures.

Required work:
- Distinguish a capability request from an issued capability grant.
- Require issuer identity, key identifier, algorithm identifier and signature on grants.
- Define the exact signed payload and canonical encoding.
- Define issuer trust, key validity, rotation and revocation.
- Verify signatures before a grant can authorize execution.

Acceptance criteria:
- Missing issuer/signature is rejected for grants.
- Invalid signature, untrusted issuer, wrong key and altered payload are rejected.
- Test vectors are published and reproducible.

### QHP-R003 — Session and capability lifetime enforcement is incomplete
**Priority:** P1 — required before implementation release

The reference model checks that session lifetime is positive but does not compare it with a real session deadline. The capability expiry and session expiry need one normative rule.

Required work:
- Define session creation time and expiry.
- Enforce effective expiry as the minimum of capability expiry and session expiry.
- Define clock source, permitted skew and behavior under clock uncertainty.
- Specify expiry checks at authorization and immediately before execution.

Acceptance criteria:
- Expired sessions and grants are rejected.
- A grant cannot extend a shorter session.
- Boundary and clock-skew tests are included.

### QHP-R004 — Replay protection and nonce handling are incomplete
**Priority:** P1 — required before implementation release

The test harness uses a process-local replay cache. It does not establish durable or distributed replay protection. The responder nonce is not consumed by the replay guard. An explicitly empty responder nonce is replaced by a generated value because the implementation uses a truthiness fallback.

Required work:
- Validate both nonce inputs explicitly.
- Specify nonce length, entropy and generation requirements.
- Bind nonces to peer identities, session identifiers and the authenticated transcript.
- Define replay-cache scope, retention, concurrency and restart behavior.
- Define replay behavior across multiple responder instances.

Acceptance criteria:
- Empty and malformed nonce inputs are rejected.
- Reuse of either nonce/session tuple is rejected within the defined replay domain.
- Concurrent and restart tests demonstrate the declared guarantees.

### QHP-R005 — Normative transcript and wire profile are incomplete
**Priority:** P1 — required before interoperability

QHP-001 lists transcript fields beyond those currently included in the Python reference digest. The repository does not yet define a complete wire encoding, message framing or canonical serialization profile.

Required work:
- Define every handshake message and field.
- Define canonical serialization and duplicate/unknown-field behavior.
- Bind protocol version, negotiated algorithms, peer identities, credential fingerprints, nonces, schema versions, purpose and requested scopes.
- Use the reviewed secure transport's transcript/key schedule; do not introduce a custom cryptographic transcript primitive.
- Define downgrade and algorithm-agility behavior.

Acceptance criteria:
- Normative message fixtures and canonical byte encodings are published.
- Altering any security-relevant negotiated field causes authentication/transcript verification failure.
- Two independent implementations interoperate against the same vectors.

### QHP-R006 — Authorization semantics need an executable policy decision
**Priority:** P1 — required before implementation release

The current `authorize_capability()` checks selected invariants but does not evaluate action, resource and scope against a normative policy. A return value of `True` is only a partial gate and must not be interpreted as a complete authorization decision.

Required work:
- Define the policy input and decision contract.
- Match actor, action, resource, scope, purpose, policy version, expiry and revocation.
- Specify deny-by-default behavior and conflict resolution.
- Return a structured decision with reasons and policy provenance.
- Require the executor to re-evaluate or cryptographically verify the decision immediately before state change.

Acceptance criteria:
- Unauthorized action/resource/scope combinations are denied.
- Ambiguous policy inputs fail closed.
- Decision fixtures are deterministic and independently reproducible.

## 5. Additional recommendations

- Define a concrete TLS 1.3 deployment profile, including service identity validation and certificate status handling.
- Specify the post-quantum hybrid profile only after confirming interoperable library and certificate support; define downgrade resistance and exact algorithm identifiers.
- Define approval signature verification, approver authority, request binding, expiry and revocation.
- Specify audit record signing, key custody, trusted-time assumptions, retention, external anchoring and reconciliation.
- Add message-size limits, timeouts, rate limits, quotas and parser fuzzing.
- Verify the canonical CODEX source and exact clause mapping before claiming formal normative alignment.
- Keep the research evidence layer informational: it must never be treated as an authorization oracle.

## 6. Proposed release gates

A release must not claim protocol conformance until all applicable gates pass:

1. Normative wire encoding and version negotiation are complete.
2. Cryptographic profile and key-management requirements are implemented using reviewed libraries.
3. Capability grants, signatures, scope semantics, policy evaluation and revocation are enforced.
4. Negative security tests, parser fuzzing and concurrency/restart tests pass.
5. Two independently operated implementations interoperate against published vectors.
6. Independent cryptographic and application-security reviews are completed and findings dispositioned.
7. Reproducible evidence is published against an immutable release and commit.

## 7. Status vocabulary

- **CI PASS:** repository test workflow completed successfully.
- **TEST-ONLY MODEL:** deterministic control-flow model with externally supplied trust/approval results.
- **SPECIFIED / PROPOSED:** design exists; production behavior is not established.
- **CONFORMANT:** may be used only after the normative conformance gates are met.
- **SECURE:** must not be claimed solely from passing unit tests or using named algorithms.

## 8. Final disposition

**QHP-001 is a promising architecture proposal, but not implementation-ready.**

Prioritize QHP-R001 and QHP-R002 first because ambiguous scope and unauthenticated grants undermine the core authorization boundary. Complete QHP-R003 through QHP-R006 before treating an implementation as eligible for security review or interoperability claims.

This review records findings and recommendations only. It does not modify the normative QHP-001 specification or claim that any corrective action has been implemented.
