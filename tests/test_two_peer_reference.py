import unittest
from datetime import datetime, timedelta, timezone

from reference.qhp_reference import (
    HandshakeError, ReferencePeer, ReplayGuard, authorize_capability,
    canonical_digest, capability_without_approval,
)


class TwoPeerHandshakeTests(unittest.TestCase):
    def setUp(self):
        self.guard = ReplayGuard()
        self.responder = ReferencePeer("peer-b", {"peer-a"}, self.guard)

    def handshake(self, **overrides):
        args = {
            "initiator_id": "peer-a",
            "purpose": "research.read",
            "nonce_i": "nonce-a-001",
            "nonce_r": "nonce-b-001",
            "authenticated_channel": True,
        }
        args.update(overrides)
        return self.responder.establish_session(**args)

    def test_two_peers_establish_transcript_bound_session(self):
        session = self.handshake()
        self.assertEqual(("peer-a", "peer-b"), (session.initiator, session.responder))
        self.assertEqual(64, len(session.transcript_sha256))

    def test_transcript_changes_when_purpose_changes(self):
        first = self.handshake()
        second = self.handshake(nonce_i="nonce-a-002", purpose="research.write")
        self.assertNotEqual(first.transcript_sha256, second.transcript_sha256)

    def test_unauthenticated_transport_fails_closed(self):
        with self.assertRaisesRegex(HandshakeError, "authenticated transport"):
            self.handshake(authenticated_channel=False)

    def test_untrusted_peer_is_rejected(self):
        with self.assertRaisesRegex(HandshakeError, "untrusted"):
            self.handshake(initiator_id="attacker")

    def test_unsupported_version_is_rejected(self):
        with self.assertRaisesRegex(HandshakeError, "unsupported"):
            self.handshake(negotiated_version="QHP-001/0.0")

    def test_replayed_nonce_is_rejected(self):
        self.handshake()
        with self.assertRaisesRegex(HandshakeError, "replayed"):
            self.handshake(nonce_r="nonce-b-002")

    def test_invalid_equal_nonces_are_rejected(self):
        with self.assertRaisesRegex(HandshakeError, "responder nonce"):
            self.handshake(nonce_r="nonce-a-001")


class CapabilityGateTests(unittest.TestCase):
    def setUp(self):
        peer = ReferencePeer("peer-b", {"peer-a"}, ReplayGuard())
        self.session = peer.establish_session(
            initiator_id="peer-a", purpose="research.read", nonce_i="fresh-a",
            nonce_r="fresh-b", authenticated_channel=True,
        )
        self.cap = {
            "capability_id": "cap-1",
            "actor": {"actor_id": "peer-a", "actor_type": "agent"},
            "action": "research.read",
            "resource": "tlt://claims/claim-1",
            "scope": {"operations": ["read"]},
            "expiry": (datetime.now(timezone.utc) + timedelta(minutes=5)).isoformat(),
            "session_lifetime_seconds": 300,
            "policy_version": "policy-1",
            "human_approval_required": False,
            "audit_requirements": ["decision_record"],
        }

    def test_matching_unexpired_capability_passes_selected_gate(self):
        self.assertTrue(authorize_capability(self.cap, session=self.session))

    def test_wrong_actor_is_rejected(self):
        self.cap["actor"]["actor_id"] = "peer-other"
        with self.assertRaisesRegex(HandshakeError, "actor"):
            authorize_capability(self.cap, session=self.session)

    def test_expired_capability_is_rejected(self):
        self.cap["expiry"] = (datetime.now(timezone.utc) - timedelta(seconds=1)).isoformat()
        with self.assertRaisesRegex(HandshakeError, "expired"):
            authorize_capability(self.cap, session=self.session)

    def test_required_approval_without_record_is_rejected(self):
        self.cap["human_approval_required"] = True
        with self.assertRaisesRegex(HandshakeError, "approval missing"):
            authorize_capability(self.cap, session=self.session)

    def test_approval_must_bind_request_and_be_verified(self):
        self.cap["human_approval_required"] = True
        self.cap["approval"] = {
            "decision": "APPROVE",
            "bound_request_digest": canonical_digest(capability_without_approval(self.cap)),
            "signature": "test-only",
        }
        with self.assertRaisesRegex(HandshakeError, "not verified"):
            authorize_capability(self.cap, session=self.session)
        self.assertTrue(authorize_capability(
            self.cap, session=self.session,
            approval_verifier=lambda approval, actor: actor == "peer-a",
        ))

    def test_reject_decision_is_never_authorized(self):
        self.cap["human_approval_required"] = True
        self.cap["approval"] = {"decision": "REJECT"}
        with self.assertRaisesRegex(HandshakeError, "missing or rejected"):
            authorize_capability(self.cap, session=self.session)


if __name__ == "__main__":
    unittest.main(verbosity=2)
