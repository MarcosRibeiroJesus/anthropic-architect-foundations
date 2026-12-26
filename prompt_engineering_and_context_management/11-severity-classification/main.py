import json
from severity import build_classification

EXAMPLES = [
    {"severity": "critical", "finding": "Active production API credentials are publicly exposed.", "evidence": "The incident report confirms the credentials are active and accessible without authentication.", "rationale": "Confirmed exposure of active production credentials meets the critical security-impact criterion.", "needs_review": False},
    {"severity": "high", "finding": "Invoice line items sum to 1,250.00 but the reported total is 1,050.00.", "evidence": "Recalculation confirms a 200.00 discrepancy.", "rationale": "A confirmed arithmetic mismatch can produce a materially incorrect financial result.", "needs_review": False},
    {"severity": "medium", "finding": "The report omits a required department metadata field.", "evidence": "The template requires department, but the field is blank.", "rationale": "This affects a secondary reporting requirement but does not alter calculations or core functionality.", "needs_review": False},
    {"severity": "low", "finding": "The report uses 26 Dec 2026 instead of 2026-12-26.", "evidence": "Both representations identify the same date and the display is human-readable only.", "rationale": "This is a cosmetic formatting variation with no semantic or processing impact.", "needs_review": False},
    {"severity": "high", "finding": "A payment may have been processed twice.", "evidence": "Two similar transaction references appear, but settlement status is unknown.", "rationale": "Evidence is insufficient to confirm duplicate settlement; verify payment status before final severity assignment.", "needs_review": True}
]

if __name__ == "__main__":
    for item in EXAMPLES:
        print(json.dumps(build_classification(**item), indent=2))
