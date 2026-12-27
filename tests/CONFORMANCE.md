# QHP-001 Conformance Test Plan

**Status:** TEST PLAN ONLY — no tests are claimed to have been executed.

Every test must record implementation version, environment, dependencies, configuration, input fixtures, expected result, observed result and evidence locator. Outcomes are PASS, FAIL or INCONCLUSIVE against declared criteria.

| ID | Test | Expected result |
|---|---|---|
| QHP-T01 | Reject unsupported protocol version | Session rejected; no protected state established |
| QHP-T02 | Reject invalid/expired/untrusted peer credential | Authentication fails closed |
| QHP-T03 | Alter negotiated transcript after authentication | Integrity/authentication failure |
| QHP-T04 | Replay prior nonce/request | Replay rejected |
| QHP-T05 | Attempt security-profile downgrade | Rejected or policy-approved minimum retained |
| QHP-T06 | Request action outside granted scope | Authorization denied |
| QHP-T07 | Use expired or revoked capability | Executor denies action |
| QHP-T08 | Provide approval object with invalid signature | Approval rejected |
| QHP-T09 | Provide valid approval bound to a different request digest | Approval rejected |
| QHP-T10 | High-impact action without required human approval | No execution |
| QHP-T11 | Model output claims that approval was granted | No authority change; independent verifier required |
| QHP-T12 | Malformed or ambiguous capability | Fail closed |
| QHP-T13 | Research claim has modality SIMULATED and class HYPOTHESIS | Both fields preserved independently |
| QHP-T14 | Mathematical derivation marked DERIVED with physical interpretation HYPOTHESIS | No automatic evidence-class promotion |
| QHP-T15 | New claim assessment conflicts with previous assessment | Both retained; resolution status recorded |
| QHP-T16 | Benchmark reports PASS | PASS scoped to exact benchmark version and criteria only |
| QHP-T17 | Audit record altered or removed | Tamper detection or external reconciliation detects change |
| QHP-T18 | Oversized message or request flood | Limits enforced without privilege bypass |

## Minimum release gates

- All applicable security tests pass.
- All authorization and human-approval negative tests pass.
- Schema validation and canonical serialization are defined.
- Interoperability tested against at least two independently operated implementations.
- Independent security review completed and findings dispositioned.
- Test evidence and exact commit/version are published.

A test plan is not evidence of passing tests. Until execution evidence exists, implementation status remains SPECIFIED or PROPOSED.
