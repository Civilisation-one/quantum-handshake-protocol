"""QHP-001 control-flow reference model.

SECURITY LIMITATION: this is a deterministic protocol-logic test model, not a
network protocol, TLS implementation, cryptographic handshake, or production
authorization service. The caller supplies the authenticated-channel result
and approval verifier. Production deployments MUST use reviewed TLS 1.3,
identity validation, a defined wire profile, and independently enforced policy.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
import hashlib
import json
import secrets
from typing import Callable, Iterable


class HandshakeError(Exception):
    """Raised when a QHP reference-state invariant is violated."""


class ReplayGuard:
    """Process-local nonce cache for tests; not durable or distributed."""

    def __init__(self) -> None:
        self._seen: set[tuple[str, str]] = set()

    def consume(self, peer_id: str, nonce: str) -> None:
        key = (peer_id, nonce)
        if key in self._seen:
            raise HandshakeError("replayed nonce")
        self._seen.add(key)


@dataclass(frozen=True)
class Session:
    initiator: str
    responder: str
    protocol_version: str
    purpose: str
    nonce_i: str
    nonce_r: str
    transcript_sha256: str


def canonical_digest(value: object) -> str:
    """Stable digest of JSON-compatible data; not a signature."""
    encoded = json.dumps(
        value, sort_keys=True, separators=(",", ":"), ensure_ascii=False
    ).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


class ReferencePeer:
    """Minimal two-peer state machine with external trust/crypto boundaries."""

    VERSION = "QHP-001/0.1"

    def __init__(
        self,
        peer_id: str,
        trusted_peer_ids: Iterable[str],
        replay_guard: ReplayGuard,
    ) -> None:
        self.peer_id = peer_id
        self.trusted_peer_ids = set(trusted_peer_ids)
        self.replay_guard = replay_guard

    def establish_session(
        self,
        *,
        initiator_id: str,
        purpose: str,
        nonce_i: str,
        authenticated_channel: bool,
        negotiated_version: str = VERSION,
        nonce_r: str | None = None,
    ) -> Session:
        if not authenticated_channel:
            raise HandshakeError("authenticated transport required")
        if initiator_id not in self.trusted_peer_ids:
            raise HandshakeError("untrusted initiator identity")
        if negotiated_version != self.VERSION:
            raise HandshakeError("unsupported or downgraded protocol version")
        if not purpose.strip() or not nonce_i.strip():
            raise HandshakeError("purpose and initiator nonce are required")

        self.replay_guard.consume(initiator_id, nonce_i)
        responder_nonce = nonce_r or secrets.token_urlsafe(24)
        if not responder_nonce.strip() or responder_nonce == nonce_i:
            raise HandshakeError("invalid responder nonce")

        transcript = {
            "protocol": self.VERSION,
            "initiator": initiator_id,
            "responder": self.peer_id,
            "purpose": purpose,
            "nonce_i": nonce_i,
            "nonce_r": responder_nonce,
        }
        return Session(
            initiator=initiator_id,
            responder=self.peer_id,
            protocol_version=self.VERSION,
            purpose=purpose,
            nonce_i=nonce_i,
            nonce_r=responder_nonce,
            transcript_sha256=canonical_digest(transcript),
        )


def authorize_capability(
    capability: dict,
    *,
    session: Session,
    now: datetime | None = None,
    approval_verifier: Callable[[dict, str], bool] | None = None,
) -> bool:
    """Evaluate narrow capability bindings; signature verification is injected.

    This checks selected policy invariants only. It does not validate the JSON
    schema, issuer trust chain, capability signature, revocation, or policy
    semantics. Those remain mandatory external production checks.
    """
    now = now or datetime.now(timezone.utc)
    if now.tzinfo is None:
        raise HandshakeError("comparison time must be timezone-aware")

    required = {
        "capability_id", "actor", "action", "resource", "scope", "expiry",
        "session_lifetime_seconds", "policy_version",
        "human_approval_required", "audit_requirements",
    }
    if not isinstance(capability, dict) or not required.issubset(capability):
        raise HandshakeError("incomplete capability")
    actor = capability["actor"]
    if not isinstance(actor, dict) or actor.get("actor_id") != session.initiator:
        raise HandshakeError("capability actor does not match authenticated peer")
    if capability["session_lifetime_seconds"] <= 0:
        raise HandshakeError("invalid session lifetime")
    if not capability["policy_version"] or not capability["audit_requirements"]:
        raise HandshakeError("policy version and audit requirements are mandatory")

    try:
        expiry = datetime.fromisoformat(capability["expiry"].replace("Z", "+00:00"))
    except (AttributeError, TypeError, ValueError) as exc:
        raise HandshakeError("invalid capability expiry") from exc
    if expiry.tzinfo is None or expiry <= now:
        raise HandshakeError("capability expired or timezone missing")

    if capability["human_approval_required"]:
        approval = capability.get("approval")
        if not isinstance(approval, dict) or approval.get("decision") != "APPROVE":
            raise HandshakeError("required human approval missing or rejected")
        if approval.get("bound_request_digest") != canonical_digest(capability_without_approval(capability)):
            raise HandshakeError("approval is not bound to this capability")
        if approval_verifier is None or not approval_verifier(approval, session.initiator):
            raise HandshakeError("approval signature/authority not verified")
    return True


def capability_without_approval(capability: dict) -> dict:
    """Return the request fields whose digest an approval must bind."""
    return {k: v for k, v in capability.items() if k != "approval"}
