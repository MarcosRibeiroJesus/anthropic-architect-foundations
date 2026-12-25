import json
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent
CASES_PATH = ROOT_DIR / "verification_cases.json"


def hardcoded_anti_pattern(numbers: list[int | float]) -> int | float:
    """Anti-padrão: atende exatamente aos exemplos dados, mas falha em entradas novas."""
    if numbers == [1, 2, 3, 4]:
        return 10
    if numbers == [-5, 5, 10]:
        return 10
    raise ValueError(f"Entrada não prevista no código hardcoded: {numbers}")


def general_purpose_sum(numbers: list[int | float]) -> int | float:
    """Solução geral: funciona para qualquer lista válida, não apenas os exemplos."""
    total: int | float = 0
    for value in numbers:
        total += value
    return total


def build_steering_prompt(task: str, examples: list[dict]) -> str:
    """Exemplo de prompt alinhado à recomendação da prova."""
    examples_text = json.dumps(examples, ensure_ascii=False, indent=2)
    return (
        f"Tarefa: {task}\n\n"
        "Instrução crítica:\n"
        "- Escreva uma implementação de propósito geral que funcione para TODAS as entradas válidas.\n"
        "- Trate os exemplos abaixo apenas como casos de verificação de comportamento, "
        "não como a especificação completa.\n"
        "- Não faça hardcode nem ramifique a lógica para inputs específicos.\n\n"
        f"Exemplos de verificação:\n{examples_text}"
    )


def run_suite(label: str, fn, cases: list[dict]) -> None:
    print(f"\n=== {label} ===")
    for case in cases:
        try:
            got = fn(case["input"])
            status = "PASS" if got == case["expected_sum"] else "FAIL"
            print(f"[{status}] {case['name']}: input={case['input']} -> got={got} (expected={case['expected_sum']})")
        except Exception as exc:
            print(f"[ERROR] {case['name']}: input={case['input']} -> {type(exc).__name__}: {exc}")


def main() -> None:
    if not CASES_PATH.exists():
        raise FileNotFoundError(
            f"Arquivo de suporte não encontrado: {CASES_PATH}. "
            "Crie verification_cases.json na pasta do exemplo."
        )

    data = json.loads(CASES_PATH.read_text(encoding="utf-8"))
    verification_cases = data["verification_cases"]
    unseen_edge_cases = data["unseen_edge_cases"]

    prompt = build_steering_prompt(
        task="Implemente uma função que some todos os números de uma lista.",
        examples=verification_cases,
    )
    print("--- PROMPT RECOMENDADO ---")
    print(prompt)

    run_suite("Anti-padrão (hardcoded) nos exemplos dados", hardcoded_anti_pattern, verification_cases)
    run_suite("Anti-padrão (hardcoded) em edge cases não vistos", hardcoded_anti_pattern, unseen_edge_cases)

    run_suite("Solução geral nos exemplos dados", general_purpose_sum, verification_cases)
    run_suite("Solução geral em edge cases não vistos", general_purpose_sum, unseen_edge_cases)


if __name__ == "__main__":
    main()


# Exemplo de saída esperada (resumida):
# --- PROMPT RECOMENDADO ---
# Tarefa: Implemente uma função que some todos os números de uma lista.

# Instrução crítica:
# - Escreva uma implementação de propósito geral que funcione para TODAS as entradas válidas.
# - Trate os exemplos abaixo apenas como casos de verificação de comportamento, não como a especificação completa.
# - Não faça hardcode nem ramifique a lógica para inputs específicos.

# Exemplos de verificação:
# [
#   {
#     "name": "basic_range",
#     "input": [
#       1,
#       2,
#       3,
#       4
#     ],
#     "expected_sum": 10
#   },
#   {
#     "name": "with_negatives",
#     "input": [
#       -5,
#       5,
#       10
#     ],
#     "expected_sum": 10
#   }
# ]

# === Anti-padrão (hardcoded) nos exemplos dados ===
# [PASS] basic_range: input=[1, 2, 3, 4] -> got=10 (expected=10)
# [PASS] with_negatives: input=[-5, 5, 10] -> got=10 (expected=10)

# === Anti-padrão (hardcoded) em edge cases não vistos ===
# [ERROR] empty_list: input=[] -> ValueError: Entrada não prevista no código hardcoded: []
# [ERROR] large_unseen_values: input=[100, 250, -50] -> ValueError: Entrada não prevista no código hardcoded: [100, 250, -50]
# [ERROR] floats_and_zero: input=[0.5, 1.5, 0] -> ValueError: Entrada não prevista no código hardcoded: [0.5, 1.5, 0]

# === Solução geral nos exemplos dados ===
# [PASS] basic_range: input=[1, 2, 3, 4] -> got=10 (expected=10)
# [PASS] with_negatives: input=[-5, 5, 10] -> got=10 (expected=10)

# === Solução geral em edge cases não vistos ===
# [PASS] empty_list: input=[] -> got=0 (expected=0)
# [PASS] large_unseen_values: input=[100, 250, -50] -> got=300 (expected=300)
# [PASS] floats_and_zero: input=[0.5, 1.5, 0] -> got=2.0 (expected=2.0)