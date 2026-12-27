import json
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "schemas" / "capability.schema.json"


def valid_capability():
    now = datetime.now(timezone.utc)
    expiry = now + timedelta(minutes=10)
    return {
        "capability_id": "cap-test-001",
        "actor": {
            "actor_id": "node:test-a",
            "actor_type": "agent",
            "credential_fingerprint": "sha256:example-fingerprint"
        },
        "action": "research.read",
        "resource": "tlt://claims/claim-001",
        "scope": {"operations": ["read"], "fields": ["claim", "evidence"]},
        "expiry": expiry.isoformat(),
        "session_lifetime_seconds": 600,
        "policy_version": "codex-policy-test-1",
        "evidence_class_constraint": ["ESTABLISHED", "SUPPORTED", "HYPOTHESIS"],
        "human_approval_required": False,
        "audit_requirements": ["decision_record", "action_record", "provenance"],
        "issuer": "policy-authority:test",
        "signature": "test-signature-not-for-production"
    }


class CapabilitySchemaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(cls.schema)
        cls.validator = Draft202012Validator(
            cls.schema, format_checker=FormatChecker()
        )

    def assert_valid(self, instance):
        errors = list(self.validator.iter_errors(instance))
        self.assertEqual([], errors, "; ".join(e.message for e in errors))

    def assert_invalid(self, instance):
        self.assertTrue(list(self.validator.iter_errors(instance)))

    def test_schema_is_valid_draft_2020_12(self):
        Draft202012Validator.check_schema(self.schema)

    def test_valid_read_only_capability(self):
        self.assert_valid(valid_capability())

    def test_missing_actor_is_rejected(self):
        item = valid_capability()
        del item["actor"]
        self.assert_invalid(item)

    def test_empty_scope_is_schema_valid_policy_semantics_are_external(self):
        item = valid_capability()
        item["scope"] = {}
        self.assert_valid(item)  # Scope semantics are policy-defined; empty object is schema-valid.

    def test_unknown_evidence_class_is_rejected(self):
        item = valid_capability()
        item["evidence_class_constraint"] = ["CERTAIN"]
        self.assert_invalid(item)

    def test_unknown_top_level_property_is_rejected(self):
        item = valid_capability()
        item["unrestricted_admin"] = True
        self.assert_invalid(item)

    def test_human_approval_required_without_approval_is_rejected(self):
        item = valid_capability()
        item["human_approval_required"] = True
        self.assert_invalid(item)

    def test_approval_shape_is_accepted(self):
        item = valid_capability()
        item["human_approval_required"] = True
        item["approval"] = {
            "approval_id": "approval-001",
            "approver_id": "human:reviewer-1",
            "approved_at": datetime.now(timezone.utc).isoformat(),
            "decision": "APPROVE",
            "signature": "example-signature",
            "bound_request_digest": "sha256:request-digest"
        }
        self.assert_valid(item)

    def test_invalid_approval_decision_is_rejected(self):
        item = valid_capability()
        item["human_approval_required"] = True
        item["approval"] = {
            "approval_id": "approval-001",
            "approver_id": "human:reviewer-1",
            "approved_at": datetime.now(timezone.utc).isoformat(),
            "decision": "YES",
            "signature": "example-signature",
            "bound_request_digest": "sha256:request-digest"
        }
        self.assert_invalid(item)

    def test_expiry_must_be_date_time(self):
        item = valid_capability()
        item["expiry"] = "tomorrow"
        self.assert_invalid(item)

    def test_session_lifetime_has_upper_bound(self):
        item = valid_capability()
        item["session_lifetime_seconds"] = 86401
        self.assert_invalid(item)

    def test_audit_requirements_cannot_be_empty(self):
        item = valid_capability()
        item["audit_requirements"] = []
        self.assert_invalid(item)


if __name__ == "__main__":
    unittest.main(verbosity=2)
