# Evidence, outcome and implementation vocabulary

**Status:** PROPOSED alignment profile for QHP-001. The canonical CODEX document and exact clause references must be checked before claiming formal conformance.

## 1. Evidence classes

| Class | Meaning in QHP exchange |
|---|---|
| ESTABLISHED | Supported to the declared standard within a stated scope; assumptions and domain remain explicit. |
| SUPPORTED | Evidence provides meaningful support but does not establish the claim conclusively. |
| HYPOTHESIS | A testable explanatory or predictive proposal. |
| SPECULATION | A proposal with insufficient supporting evidence or testability at present. |
| UNKNOWN | Evidence or definition is currently insufficient to classify the claim further. |
| REFUTED | Contradicted under the stated scope and test conditions; preserve the refuting evidence and scope. |

The claim owner must supply the operational definition used for each class. Classification is scoped, versioned and reviewable; it is not a permanent property of a phrase detached from its evidence.

## 2. Orthogonal metadata

These attributes MUST NOT be collapsed into evidence class:

- **Modality:** SIMULATED, EXPERIMENTAL, OBSERVATIONAL, etc.
- **Derivation:** DERIVED, EMPIRICAL, INFERRED, etc.
- **Benchmark outcome:** PASS, FAIL, INCONCLUSIVE.
- **Implementation status:** IMPLEMENTED, PARTIAL, PROTOTYPE, SPECIFIED, PROPOSED, UNVERIFIED.

A derivation is not automatically physically confirmed. An experimental label does not guarantee sound experimental design. A PASS applies only to a declared benchmark and its acceptance criteria.

## 3. Required claim record

A research claim exchanged through QHP SHOULD include:
- claim_id, claim_version, statement and claim_type;
- scope, assumptions and definitions;
- evidence_class and classification rationale;
- author, evaluator and timestamps;
- provenance references and content digests;
- modality and derivation metadata;
- test identifiers, datasets, baselines, metrics and outcomes;
- uncertainty, limitations and unresolved issues;
- links to supporting, contradicting and superseding claims.

## 4. Classification history and contradiction handling

Classification history MUST be append-only at the logical record level. A new classification creates a new assessment event; it does not erase the old one.

Contradictory results MUST be retained with:
- source and exact locator;
- date and evaluator;
- methods, data and assumptions;
- scope and applicability;
- resolution status: UNRESOLVED, PARTIALLY_RESOLVED or RESOLVED;
- explanation of why evidence is or is not comparable.

Do not force consensus by deleting dissenting results. A receiving peer may attach its own signed assessment.

## 5. Thin Line research boundary

QHP provides a structured exchange mechanism for Thin Line Theory (TLT) work. It does not certify TLT as a physical theory. Mathematical consistency, empirical fit, predictive performance and physical interpretation are separate questions and require separate evidence.

For example, a theorem may be ESTABLISHED relative to explicit axioms while a claim that the theorem describes nature remains HYPOTHESIS or UNKNOWN. This distinction must survive serialization, summarization and model-to-model transfer.
