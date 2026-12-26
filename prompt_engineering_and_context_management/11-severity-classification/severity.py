import json
from pathlib import Path
from jsonschema import Draft202012Validator

HERE = Path(__file__).resolve().parent
SCHEMA = json.loads((HERE / "severity_schema.json").read_text(encoding="utf-8"))


def validate_classification(result):
    validator = Draft202012Validator(SCHEMA)
    errors = sorted(validator.iter_errors(result), key=lambda e: (list(e.path), e.message))
    if errors:
        details = [f"{'.'.join(map(str, e.path)) or '<root>'}: {e.message}" for e in errors]
        raise ValueError("Invalid classification:\n- " + "\n- ".join(details))
    return True


def build_classification(severity, finding, evidence, rationale, needs_review=False):
    result = {"severity": severity, "finding": finding, "evidence": evidence,
              "rationale": rationale, "needs_review": needs_review}
    validate_classification(result)
    return result
