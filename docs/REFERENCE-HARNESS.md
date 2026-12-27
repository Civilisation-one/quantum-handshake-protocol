# QHP-001 Two-Peer Reference Harness

**Status:** TEST-ONLY MODEL — not production protocol code.

## Purpose

Provide executable tests of selected QHP control-flow invariants before implementing a real interoperable protocol. The model is intentionally explicit about the cryptographic and deployment boundaries it does not implement.

## Covered properties

- An externally asserted authenticated channel is required.
- The responder accepts only allowlisted initiator identities.
- Unsupported protocol versions fail closed.
- Initiator nonces cannot be reused within the in-memory replay guard.
- Purpose and both nonces are included in a canonical transcript digest.
- Capability actor identity must match the authenticated initiator.
- Expired or malformed capabilities fail closed.
- Required human approval must be an approval decision, bind the request digest, and pass an injected verifier.

## Not covered

TLS 1.3 negotiation, certificate-chain and service-name validation, key exchange, signature algorithms, capability signature verification, distributed replay storage, revocation, wire encoding, message framing, network concurrency, denial-of-service controls, secure key custody, or active attacker testing.

## Run

```bash
python -m unittest discover -s tests -p "test_*.py" -v
```

A PASS means only that these deterministic model tests passed. It does not mean the protocol is secure or conformant.
