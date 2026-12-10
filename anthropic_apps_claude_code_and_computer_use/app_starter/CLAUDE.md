# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

Run from `app_starter/` (the project root with `pyproject.toml`). Dependencies are managed with `uv`.

```bash
uv venv                      # create .venv (already done here)
uv pip install -e .          # install the package in editable mode
uv run main.py              # start the MCP server (stdio; blocks, so don't run it to "check" things)
uv run pytest                # run all tests
uv run pytest tests/test_document.py::TestBinaryDocumentToMarkdown::test_binary_document_to_markdown_with_pdf   # single test
uv run python -c "from main import mcp; import asyncio; print([t.name for t in asyncio.run(mcp.list_tools())])"  # list registered tools
```

There is no linter or formatter configured in `pyproject.toml`.

If `VIRTUAL_ENV` points at a different venv (the repo-root `.venv`), `uv run` prints a warning and ignores it. Use `--active` only if you mean to target that environment; otherwise leave it alone.

## Conventions

- Every function argument and return value gets a concrete type annotation (`float`, `bytes`, `str`, `list[str]`, etc.). Don't leave arguments untyped, and don't use `Any` where a specific type applies.

## Architecture

The project is a small FastMCP server (`mcp` 1.8.0 pinned in `pyproject.toml`) that exposes Python functions as MCP tools.

- `main.py` creates the server (`FastMCP("docs")`), imports tool functions, and registers each one with `mcp.tool()(fn)`. **Registering a tool is done here, in `main.py`, not inside the tool module.** A function in `tools/` is not exposed to clients until it is registered here.
- `tools/math.py` holds `add`, the only tool currently registered.
- `tools/document.py` holds `binary_document_to_markdown(binary_data, file_type)`, a helper built on `markitdown` that converts DOCX/PDF bytes to markdown. It is **not** registered as an MCP tool yet, even though the README describes the project as "Document Tools". Exposing it means writing a tool wrapper with the conventions below and registering it in `main.py`.
- `tests/test_document.py` tests the document helper against fixtures in `tests/fixtures/` (`mcp_docs.docx`, `mcp_docs.pdf`). Tests call the functions directly; they do not go through the MCP server.

Because `mcp.tool()(fn)` returns the original function unchanged, tool functions remain ordinary Python callables and can be imported and tested directly.

## Defining MCP tools

These conventions come from `README.md` ("Development > Tool Definitions") and match `tools/math.py`.

- **Plain functions with type hints.** The tool's input schema is generated from the signature, and the return type is part of the contract. Use `float`, `str`, etc., and keep the return type honest (e.g. `-> float`).
- **Describe each parameter with pydantic `Field`.** Put the parameter description in the `Field(description=...)` default, not in the docstring:

  ```python
  from pydantic import Field

  def add(
      a: float = Field(description="First number to add"),
      b: float = Field(description="Second number to add"),
  ) -> float:
      ...
  ```

- **The docstring is the tool description the model sees.** Structure it as the README asks:
  1. A one-line summary as the first line.
  2. A detailed explanation of what the tool does, including edge cases such as input types.
  3. "When to use" and, where it matters, "When not to use" guidance, so the model can choose the tool correctly.
  4. Usage examples with expected input and output (`>>>` doctest style, as in `add`).
- **Register in `main.py`** with `mcp.tool()(fn)`. Don't decorate functions in `tools/` with `@mcp.tool()`: that would require importing the server into the tool module.
- **Keep the tool body free of MCP concerns.** Put logic in `tools/` so it can be unit-tested without starting the server, as `binary_document_to_markdown` is.
- When adding a tool, add a test in `tests/` that calls the function directly, and check that it appears in the `list_tools()` output above.
