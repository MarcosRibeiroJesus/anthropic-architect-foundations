import json
from dataclasses import asdict, dataclass
from decimal import Decimal
from pathlib import Path
from typing import Literal

ROOT_DIR = Path(__file__).resolve().parent
INPUT_PATH = ROOT_DIR / "sample_report.json"
OUTPUT_PATH = ROOT_DIR / "merge_gate_result.json"

MergeAction = Literal["AUTO_MERGE", "ROUTE_TO_HUMAN_REVIEW"]


@dataclass(frozen=True)
class ConflictExtractionResult:
    report_id: str
    stated_total: float
    calculated_total: float
    conflict_detected: bool
    delta: float
    merge_action: MergeAction


def extract_and_check_conflict(
    raw_report: dict,
    tolerance: Decimal = Decimal("0.01"),
) -> ConflictExtractionResult:
    entries = raw_report.get("entries", [])
    calculated = sum((Decimal(str(entry["amount"])) for entry in entries), Decimal("0"))
    stated = Decimal(str(raw_report["stated_total"]))

    delta = abs(stated - calculated)
    conflict_detected = delta > tolerance
    merge_action: MergeAction = (
        "ROUTE_TO_HUMAN_REVIEW" if conflict_detected else "AUTO_MERGE"
    )

    return ConflictExtractionResult(
        report_id=raw_report["report_id"],
        stated_total=float(stated),
        calculated_total=float(calculated),
        conflict_detected=conflict_detected,
        delta=float(delta),
        merge_action=merge_action,
    )


def main() -> None:
    if not INPUT_PATH.exists():
        raise FileNotFoundError(
            f"Arquivo de entrada não encontrado: {INPUT_PATH}. "
            "Crie sample_report.json na pasta do exemplo antes de executar."
        )

    raw_report = json.loads(INPUT_PATH.read_text(encoding="utf-8"))
    result = extract_and_check_conflict(raw_report)

    OUTPUT_PATH.write_text(
        json.dumps(asdict(result), indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    print(f"Resultado salvo em: {OUTPUT_PATH}\n")
    print(json.dumps(asdict(result), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()

# Exemplo de conteúdo do arquivo sample_report.json:
# Resultado salvo em: C:\Users\mrj84\Documents\Learning\Claude Architect Foundations\anthropic-architect-foundations\context_management_and_reliability\merge_gate_result.json

# {
#   "report_id": "FIN-2026-08",
#   "stated_total": 150.0,
#   "calculated_total": 125.0,
#   "conflict_detected": true,
#   "delta": 25.0,
#   "merge_action": "ROUTE_TO_HUMAN_REVIEW"
# }