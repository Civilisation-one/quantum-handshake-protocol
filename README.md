# Quantum Handshake Protocol (QHP)

**Repository:** Civilisation.One / quantum-handshake-protocol  
**Specification:** QHP-001  
**Version:** 0.1.0  
**Status:** PROPOSED — specification baseline; not an implemented or validated protocol  
**Normative alignment:** Civilisation.One CODEX vocabulary and governance provisions as supplied for this design; canonical CODEX source mapping remains to be verified.

QHP defines a secure, permissioned handshake for federating independent AI systems with the Thin Line research framework and Civilisation.One services.

It is a protocol design, not a claim of quantum communication, quantum computation, or experimental validation of Thin Line Theory.

## Design boundaries

- **Transport security:** authenticated, confidential and integrity-protected channels using reviewed standards.
- **Peer identity:** cryptographically verifiable identities and explicit trust policy.
- **AI interoperability:** declared capabilities, model/provider metadata, task scope and data-handling constraints.
- **Thin Line interface:** exchange of versioned claims, equations, assumptions, evidence and reproducible test definitions. No theory claim is promoted by handshake success.
- **Civilisation.One governance:** purpose-bound capabilities, least privilege, human approval for consequential actions, attributable audit records and fail-closed authorization.
- **Execution:** a peer's model output is data. It cannot grant itself authority or authorize another peer.

## Repository map

- [Protocol specification](docs/QHP-001.md)
- [Capability object schema](schemas/capability.schema.json)
- [Threat model](docs/THREAT-MODEL.md)
- [Conformance tests](tests/CONFORMANCE.md)
- [Evidence and status vocabulary](docs/EVIDENCE-MODEL.md)

## Security posture

The initial design profiles conventional authenticated TLS 1.3 for transport, with a post-quantum migration path based on standardized algorithms and implementation support. A proposed hybrid profile may combine X25519 with ML-KEM-768 for key establishment and use ML-DSA-65 for signatures, subject to library/provider support and independent review. Do not invent a custom cryptographic handshake.

QHP does not itself implement cryptography. Implementations must use maintained, audited libraries and follow current standards and deployment guidance.

## Important distinctions

- Authentication is not authorization.
- Authorization is not execution.
- A valid signature proves control of a key under the trust model; it does not prove that a claim is true.
- PASS means only that a declared benchmark's acceptance criteria were met.
- SIMULATED, EXPERIMENTAL and DERIVED describe modality or derivation, not evidence class.
- Post-quantum cryptography is not quantum key distribution (QKD).

## Current implementation status

**SPECIFIED / PROPOSED.** No production code, interoperability test, cryptographic audit, deployment, QKD link, or physical validation of Thin Line Theory is asserted by this repository baseline.

## Contribution rule

Changes to normative protocol behaviour require versioned proposals, threat-model review, reproducible tests and explicit maintainer approval. Preserve prior classifications and contradictory evidence; do not silently rewrite research history.

## Two-peer reference harness

A deliberately limited protocol-logic model is available in `reference/qhp_reference.py`, with tests in `tests/test_two_peer_reference.py`. It exercises state-machine gates, trusted-peer allowlisting, protocol-version rejection, nonce replay rejection, transcript binding, capability actor/expiry checks, and fail-closed approval handling.

**This is not a cryptographic or network implementation.** The harness receives an externally asserted authenticated-channel result and an injected approval verifier. Its replay cache is process-local. It does not establish TLS, validate certificates, verify capability signatures, implement revocation, define a wire encoding, or prove resistance to an active network attacker. Passing these tests is protocol-logic evidence only; it is not QHP conformance or a security audit.
