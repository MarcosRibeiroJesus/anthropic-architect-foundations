from collections import defaultdict
from dataclasses import dataclass
from pprint import pprint


@dataclass
class ExtractionRecord:
    request_type: str  # ex.: "direct_billing", "forwarded_email", "refund_claim"
    predictions: dict[str, tuple[str, float]]  # campo -> (valor_previsto, confidence)
    expected: dict[str, str]  # campo -> valor_rotulado


def evaluate_segments(records: list[ExtractionRecord], high_conf_threshold: float = 0.90) -> dict:
    by_field = defaultdict(lambda: {"total": 0, "correct": 0, "high_conf_total": 0, "high_conf_correct": 0})
    by_type_field = defaultdict(lambda: {"total": 0, "correct": 0})

    for rec in records:
        for field, expected_val in rec.expected.items():
            pred_val, conf = rec.predictions[field]
            is_correct = pred_val.strip().lower() == expected_val.strip().lower()

            # 1. Métrica por campo (e calibração na faixa de alta confiança)
            f_stats = by_field[field]
            f_stats["total"] += 1
            f_stats["correct"] += int(is_correct)
            if conf >= high_conf_threshold:
                f_stats["high_conf_total"] += 1
                f_stats["high_conf_correct"] += int(is_correct)

            # 2. Métrica cruzada: tipo de requisição x campo
            key = (rec.request_type, field)
            by_type_field[key]["total"] += 1
            by_type_field[key]["correct"] += int(is_correct)

    report = {"by_field": {}, "by_request_type_and_field": {}}

    for field, s in by_field.items():
        hc_acc = (s["high_conf_correct"] / s["high_conf_total"]) if s["high_conf_total"] else None
        report["by_field"][field] = {
            "accuracy": round(s["correct"] / s["total"], 4),
            "high_conf_accuracy": round(hc_acc, 4) if hc_acc is not None else None,
            "n_high_conf": s["high_conf_total"],
        }

    for (req_type, field), s in by_type_field.items():
        report["by_request_type_and_field"][f"{req_type}::{field}"] = {
            "accuracy": round(s["correct"] / s["total"], 4),
            "n": s["total"],
        }

    return report


def decide_automation_policy(report: dict, min_acc: float = 0.98, min_samples: int = 50) -> dict[str, str]:
    """Decide por segmento (request_type::field) se pode automatizar ou exige revisão."""
    policy = {}
    for segment, metrics in report["by_request_type_and_field"].items():
        if metrics["n"] >= min_samples and metrics["accuracy"] >= min_acc:
            policy[segment] = "automate_with_sampling"
        else:
            policy[segment] = "human_review_required"
    return policy


if __name__ == "__main__":
    sample_records = [
        ExtractionRecord(
            request_type="direct_billing",
            predictions={"order_number": ("ORD-48213", 0.99), "charge_amount": ("62.40", 0.98), "dispute_reason": ("duplicate", 0.95)},
            expected={"order_number": "ORD-48213", "charge_amount": "62.40", "dispute_reason": "duplicate"},
        ),
        ExtractionRecord(
            request_type="forwarded_email",
            predictions={"order_number": ("ORD-48213", 0.96), "charge_amount": ("62.40", 0.94), "dispute_reason": ("damaged", 0.93)},
            expected={"order_number": "ORD-48213", "charge_amount": "62.40", "dispute_reason": "unauthorized_charge"},
        ),
    ]

    report = evaluate_segments(sample_records, high_conf_threshold=0.90)
    print("Relatório:")
    pprint(report, sort_dicts=False, width=100)

    print("\nPolítica:")
    pprint(
        decide_automation_policy(report, min_acc=0.98, min_samples=1),
        sort_dicts=False,
        width=100,
    )

    # Exemplo de saída esperada:
# python ".\context_management_and_reliability\measure_acurracy_by_request_type_and_by_field.py"
# Relatório:
# {'by_field': 
# {'order_number': {'accuracy': 1.0, 'high_conf_accuracy': 1.0, 'n_high_conf': 2},
#               
# 'charge_amount': {'accuracy': 1.0, 'high_conf_accuracy': 1.0, 'n_high_conf': 2},
#               
# 'dispute_reason': {'accuracy': 0.5, 'high_conf_accuracy': 0.5, 'n_high_conf': 2}},
#  
# 'by_request_type_and_field': 
# {'direct_billing::order_number': {'accuracy': 1.0, 'n': 1},
#                                
# 'direct_billing::charge_amount': {'accuracy': 1.0, 'n': 1},
#                                
# 'direct_billing::dispute_reason': {'accuracy': 1.0, 'n': 1},
#                                
# 'forwarded_email::order_number': {'accuracy': 1.0, 'n': 1},
#                                
# 'forwarded_email::charge_amount': {'accuracy': 1.0, 'n': 1},
#                                
# 'forwarded_email::dispute_reason': {'accuracy': 0.0, 'n': 1}}}

# Política:
# {'direct_billing::order_number': 'automate_with_sampling',
#  'direct_billing::charge_amount': 'automate_with_sampling',
#  'direct_billing::dispute_reason': 'automate_with_sampling',
#  'forwarded_email::order_number': 'automate_with_sampling',
#  'forwarded_email::charge_amount': 'automate_with_sampling',
#  'forwarded_email::dispute_reason': 'human_review_required'}