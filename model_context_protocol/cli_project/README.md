# MCP Chat

MCP Chat is a command-line interface application that enables interactive chat capabilities with AI models through the Anthropic API. The application supports document retrieval, command-based prompts, and extensible tool integrations via the MCP (Model Context Protocol) architecture.

## Prerequisites

- Python 3.10 to 3.13
- Anthropic API Key

## Setup

### Step 1: Configure the environment variables

1. Create or edit the `.env` file in the project root and verify that the following variables are set correctly:

```
ANTHROPIC_API_KEY=""  # Enter your Anthropic API secret key
```

### Step 2: Install dependencies

#### Option 1: Setup with uv (Recommended)

[uv](https://github.com/astral-sh/uv) is a fast Python package installer and resolver.

1. Install uv, if not already installed:

```bash
pip install uv
```

2. Create and activate a virtual environment:

```bash
uv venv
source .venv/bin/activate      # macOS / Linux / Git Bash
```

```powershell
uv venv
.\.venv\Scripts\Activate.ps1   # Windows PowerShell
```

If PowerShell refuses to run `Activate.ps1`, run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once, or skip activation and prefix commands with `uv run`.

3. Install dependencies:

```bash
uv pip install -e .
```

4. Run the project

```bash
uv run main.py
```

#### Option 2: Setup without uv

1. Create and activate a virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

2. Install dependencies, and set `USE_UV=0` in the `.env` file:

```bash
pip install "anthropic<1" python-dotenv prompt-toolkit "mcp[cli]>=1.8.0,<2" "certifi==2026.10.18"
```

3. Run the project

```bash
python main.py
```

## Usage

### Basic Interaction

Simply type your message and press Enter to chat with the model.

### Accessing Resources (Document Retrieval)

The MCP server exposes the documents as two **resources**:

| Resource URI | MIME type | Returns |
| --- | --- | --- |
| `docs://documents` | `application/json` | List of all document IDs |
| `docs://documents/{doc_id}` | `text/plain` | Contents of one document |

The CLI uses them like this:

1. At startup, it reads `docs://documents` to load the document IDs for `@` autocompletion.
2. When you send a message, every word that starts with `@` and exactly matches a document ID is fetched from `docs://documents/{doc_id}`.
3. The fetched content goes into the prompt inside `<document id="...">` tags, so Claude answers without calling a tool.

Start the chat (use `--active` if your shell already has a different virtual environment activated):

```powershell
uv run main.py
uv run --active main.py
```

Type `@` and press **Tab** to pick a document from the list, then finish your question:

```
> What's in the @report.pdf document?

Response:
The report.pdf document contains details about the state of a 20m condenser tower.
```

You can also ask without `@`. Claude then reads the document with the `read_doc_contents` **tool** instead of the resource:

```
> What is the contents of the report.pdf document?
I'll read the contents of the report.pdf document for you.
```

#### Tips

- **Use the full ID.** A mention must match the document ID exactly. A partial mention such as `@repo` is not fetched, and Claude will ask which document you mean. Use Tab completion to avoid typos.
- **"Window too small..."** means the terminal is too narrow or short to show the completion menu. Your input can then be split across two prompts, for example `What's in the @report.pdf` and then `document?`. Make the terminal window bigger and type the question again.
- **Multiple documents:** mention several in one message, for example `Compare @report.pdf and @financials.docx`.

### Prompts (Commands)

An MCP **prompt** is a reusable, pre-written instruction that the server provides. The server author writes and tests the prompt once, and any client can then use it with its own arguments. In this CLI, each prompt is a `/` command.

#### Server side: defining a prompt (`mcp_server.py`)

Use the `@mcp.prompt` decorator. Its function parameters become the prompt's arguments, and it returns a list of messages:

```python
@mcp.prompt(
    name="format",
    description="Rewrites the contents of the document in Markdown format.",
)
def format_document(
    doc_id: str = Field(description="Id of the document to format"),
) -> list[base.Message]:
    prompt = f"""
    Your goal is to reformat a document to be written with markdown syntax.
    The id of the document you need to reformat is:
    <document_id>{doc_id}</document_id>
    ...
    Use the 'edit_document' tool to edit the document. ...
    """
    return [base.UserMessage(prompt)]
```

#### Client side: listing and getting prompts (`mcp_client.py`)

The client calls two session methods:

```python
async def list_prompts(self) -> list[types.Prompt]:
    result = await self.session().list_prompts()
    return result.prompts            # name, description and arguments of each prompt

async def get_prompt(self, prompt_name, args: dict[str, str]):
    result = await self.session().get_prompt(prompt_name, args)
    return result.messages           # the prompt text with the arguments filled in
```

#### How the CLI uses them

1. **At startup**, the CLI calls `list_prompts()`. The prompt names are used for `/` autocompletion, and the first argument name is shown as a hint, for example `/format doc_id`.
2. **When you type a command**, `core/cli_chat.py` splits `/format financials.docx` into the prompt name (`format`) and the argument (`{"doc_id": "financials.docx"}`), then calls `get_prompt()`.
3. **The returned messages** are converted to Anthropic message format and added to the conversation. Claude then follows the instructions, calling tools such as `read_doc_contents` and `edit_document` as needed.

#### Calling a prompt from the CLI

Type `/`, press **Tab** to pick a command, and then give a document ID (press Tab after it to autocomplete document IDs too):

```
> /format financials.docx
I'll start by reading the document to see its current format.
Let me read the document again to get the full content:
The document contains only a brief statement. Let me format it with proper markdown syntax:
Now let me read the final version:

Response:
# Financial Report

## Overview

These financials outline the project's budget and expenditures.
```

The lines before `Response:` are Claude's messages between tool calls: it reads the document, edits it with `edit_document`, and reads it again to check the result. The edit changes the document in the server's memory, so it lasts until the server stops.

#### Prompts vs. resources vs. tools

| MCP feature | Who controls it | In this CLI |
| --- | --- | --- |
| **Prompt** | The user chooses when to run it | `/format doc_id` |
| **Resource** | The application decides what context to add | `@report.pdf` |
| **Tool** | The model decides when to call it | `read_doc_contents`, `edit_document` |

## Development

### Adding New Documents

Edit the `mcp_server.py` file to add new documents to the `docs` dictionary.

### Implementing MCP Features

To fully implement the MCP features:

1. Complete the TODOs in `mcp_server.py`
2. Implement the missing functionality in `mcp_client.py`

### Testing the MCP Server with the Inspector

Run the MCP Inspector from the project's virtual environment, not from a global Python install:

```powershell
uv run mcp dev mcp_server.py
```

Or, with the virtual environment activated:

```powershell
mcp dev mcp_server.py
```

The Inspector UI is launched with `npx`, so Node.js must be installed.

### Linting and Typing Check

There are no lint or type checks implemented.

## Troubleshooting

### `No module named 'mcp.server.fastmcp'` when running `mcp dev`

```
ModuleNotFoundError: No module named 'mcp.server.fastmcp'. This is mcp 2.x, where FastMCP was
renamed to MCPServer ...
```

This project is written for **mcp 1.x** (`pyproject.toml` pins `mcp[cli]>=1.8.0,<2`). The error means `mcp` ran from a global Python install that has mcp 2.x, not from the project's `.venv`.

Check which `mcp` is being used:

```powershell
Get-Command mcp | Select-Object Source        # PowerShell
.\.venv\Scripts\python.exe -m pip show mcp    # should show Version: 1.x
```

Fix: use `uv run mcp dev mcp_server.py`, or activate `.venv` first. Don't downgrade the global install with `pip install "mcp<2"`, since other projects may depend on mcp 2.x.
