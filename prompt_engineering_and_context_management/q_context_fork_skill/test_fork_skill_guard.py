import pytest

from domains.d2_prompt_context_management.q_context_fork_skill.fork_skill_guard import (
    parse_skill_frontmatter,
    project_forked_result,
)


def test_valid_fork_skill_projects_short_summary():
    skill_md = """---
name: explorer
context: fork
agent: Explore
---
Explore files.
"""
    config = parse_skill_frontmatter(skill_md)
    result = project_forked_result(config, "Found auth in src/auth.py.", max_summary_chars=100)

    assert result["isolated_context"] is True
    assert result["agent"] == "Explore"
    assert result["truncated"] is False
    assert result["main_context_summary"] == "Found auth in src/auth.py."


def test_edge_missing_frontmatter_raises():
    with pytest.raises(ValueError, match="frontmatter"):
        parse_skill_frontmatter("# Apenas markdown sem frontmatter")


def test_edge_missing_name_raises():
    skill_md = """---
context: fork
---
Body
"""
    with pytest.raises(ValueError, match="name"):
        parse_skill_frontmatter(skill_md)


def test_edge_context_not_fork_rejected():
    skill_md = """---
name: inline-skill
context: inline
---
Body
"""
    config = parse_skill_frontmatter(skill_md)
    with pytest.raises(ValueError, match="context: fork"):
        project_forked_result(config, "verbose output")


def test_edge_empty_subagent_output_rejected():
    skill_md = """---
name: explorer
context: fork
---
Body
"""
    config = parse_skill_frontmatter(skill_md)
    with pytest.raises(ValueError, match="vazia"):
        project_forked_result(config, "   \n\t  ")


def test_edge_verbose_output_truncated_and_whitespace_normalized():
    skill_md = """---
name: explorer
context: fork
---
Body
"""
    config = parse_skill_frontmatter(skill_md)
    raw = "linha 1\n\n   linha 2   " + ("x" * 200)
    result = project_forked_result(config, raw, max_summary_chars=50)

    assert result["truncated"] is True
    assert len(result["main_context_summary"]) == 50
    assert result["main_context_summary"].endswith("...")
    assert result["dropped_verbose_chars"] > 0