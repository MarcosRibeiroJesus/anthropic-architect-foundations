import re
from dataclasses import dataclass
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent
SKILL_PATH = ROOT_DIR / "SKILL.md"


@dataclass(frozen=True)
class ForkSkillConfig:
    name: str
    context: str | None
    agent: str | None
    body: str


def parse_skill_frontmatter(skill_text: str) -> ForkSkillConfig:
    match = re.match(r"^---\s*\n(.*?)\n---\s*\n(.*)$", skill_text, flags=re.DOTALL)
    if not match:
        raise ValueError("SKILL.md sem frontmatter YAML válido.")

    frontmatter_raw, body = match.groups()
    fields: dict[str, str] = {}
    for line in frontmatter_raw.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or ":" not in stripped:
            continue
        key, value = stripped.split(":", 1)
        fields[key.strip()] = value.strip().strip('"').strip("'")

    name = fields.get("name", "").strip()
    if not name:
        raise ValueError("Campo obrigatório 'name' ausente no frontmatter.")

    context = fields.get("context") or None
    agent = fields.get("agent") or None
    return ForkSkillConfig(name=name, context=context, agent=agent, body=body.strip())


def project_forked_result(
    config: ForkSkillConfig,
    verbose_subagent_output: str,
    max_summary_chars: int = 300,
) -> dict:
    if config.context != "fork":
        raise ValueError(
            f"Skill '{config.name}' não está configurada com context: fork "
            f"(atual: {config.context!r})."
        )

    cleaned = " ".join(verbose_subagent_output.split())
    if not cleaned:
        raise ValueError("Saída do subagente vazia; não há resumo para o contexto principal.")

    if len(cleaned) <= max_summary_chars:
        summary = cleaned
        truncated = False
    else:
        summary = cleaned[: max_summary_chars - 3].rstrip() + "..."
        truncated = True

    return {
        "skill": config.name,
        "isolated_context": True,
        "agent": config.agent or "default",
        "main_context_summary": summary,
        "truncated": truncated,
        "dropped_verbose_chars": max(0, len(verbose_subagent_output) - len(summary)),
    }


def main() -> None:
    if not SKILL_PATH.exists():
        raise FileNotFoundError(f"Arquivo não encontrado: {SKILL_PATH}")

    config = parse_skill_frontmatter(SKILL_PATH.read_text(encoding="utf-8"))
    sample_verbose_output = (
        "Scanning 420 files... " * 25
        + "Final finding: auth middleware lives in src/auth/middleware.py."
    )
    projected = project_forked_result(config, sample_verbose_output)
    print(projected)


if __name__ == "__main__":
    main()