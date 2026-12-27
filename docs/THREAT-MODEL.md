# QHP-001 Threat Model

**Status:** Initial design review; not a completed security audit.

## Assets

- Peer and service identity credentials;
- session keys and protected message contents;
- user prompts, private data and research artefacts;
- capability grants, approval records and policy versions;
- executors and the state they can change;
- provenance and audit records.

## Trust boundaries

1. Network boundary between independently operated peers.
2. Identity-provider and key-custody boundary.
3. Model boundary: model output is untrusted data.
4. Policy-authority boundary.
5. Human approval boundary.
6. Executor boundary.
7. Audit storage and auditor boundary.

## Adversaries and principal threats

| Threat | Example | Required mitigation |
|---|---|---|
| Impersonation | Attacker presents a false peer identity | Certificate/issuer validation, service identity binding, revocation |
| Replay | Reuses a prior request or approval | Fresh nonces, expiry, unique IDs, transcript binding |
| Downgrade | Forces weaker protocol or crypto profile | Authenticated negotiation, minimum policy, reject downgrade |
| Transcript substitution | Alters negotiated purpose or algorithms | Bind all negotiated fields to authenticated transcript |
| Prompt injection | Peer message instructs agent to ignore policy | Treat peer content as data; policy outside model control |
| Confused deputy | Agent uses its own privilege for another actor | Actor/action/resource/scope binding and executor checks |
| Approval forgery | Model emits an approval-shaped JSON object | Verify authorized approver signature and request digest |
| Privilege escalation | Broad or long-lived capability requested | Least privilege, bounded scope, short expiry, policy evaluation |
| Research poisoning | Fabricated source or altered result presented as evidence | Provenance, content digests, independent replication and review |
| Audit tampering | Deletes or rewrites action history | Access control, tamper-evident append-only records, external anchoring |
| DoS/resource exhaustion | Excessive sessions or oversized artefacts | Rate limits, quotas, size limits, timeouts, admission control |
| Key compromise | Credential or session key stolen | Hardware-backed custody where feasible, rotation, revocation, incident response |

## Security invariants

- Authentication does not grant authorization.
- Authorization does not itself execute an action.
- An executor independently checks authorization and approval.
- Model output cannot manufacture authority or human consent.
- Expired, revoked, malformed or ambiguous grants fail closed.
- The authenticated transcript includes negotiated protocol and security parameters.
- No single agent receives unrestricted authority.
- Research claim classification cannot be upgraded by successful transport or handshake.

## Residual risks

- A compromised identity authority or policy authority can issue malicious credentials or grants.
- A compromised executor may ignore policy unless constrained by independent enforcement.
- Human approval interfaces can be socially engineered.
- Provenance systems can preserve false source claims if ingestion is not independently checked.
- Cryptographic algorithm agility and hybrid composition require careful review; merely naming two algorithms does not prove a secure hybrid construction.

## Review required before deployment

Independent cryptographic review, implementation-specific threat modelling, dependency review, key-management review, privacy assessment, abuse-case testing and incident-response exercises.
