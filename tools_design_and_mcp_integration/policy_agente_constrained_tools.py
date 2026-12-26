"""Support agent whose policy tool cannot fetch arbitrary URLs.

Run:  pip install claude-agent-sdk
      export ANTHROPIC_API_KEY=...
      python policy_agent.py
The data below is invented. Replace the dictionaries with your own backends.
"""
import asyncio
import json

from claude_agent_sdk import (
    AssistantMessage,
    ClaudeAgentOptions,
    ResultMessage,
    ToolUseBlock,
    create_sdk_mcp_server,
    query,
    tool,
)

# --- Sample backends (replace with yours) ------------------------------------
POLICIES = {
    "return_policy": "Returns accepted within 30 days of delivery, unused, with receipt.",
    "refund_policy": "Refunds go to the original payment method. Above $500: human approval.",
    "billing_policy": "Billing disputes must be opened within 60 days of the charge.",
}
CUSTOMERS = {"C-100": {"name": "Ana", "status": "active"}}
ORDERS = {"O-900": {"customer_id": "C-100", "item": "Headphones", "total": 80.0,
                    "days_since_delivery": 20}}
REFUND_LIMIT = 500.0


def ok(data) -> dict:
    text = data if isinstance(data, str) else json.dumps(data)
    return {"content": [{"type": "text", "text": text}]}


def fail(message: str) -> dict:
    return {"content": [{"type": "text", "text": message}], "is_error": True}


# --- The constrained tool: an ID from a fixed list, never a URL --------------
@tool(
    "get_policy_document",
    "Returns the official text of one internal policy. Use it before answering "
    "any question about returns, refunds or billing rules. It cannot open web "
    "pages or URLs. If no policy covers the question, escalate to a human.",
    {
        "type": "object",
        "properties": {
            "policy_id": {
                "type": "string",
                "enum": list(POLICIES),
                "description": "Which policy to read",
            }
        },
        "required": ["policy_id"],
        "additionalProperties": False,
    },
)
async def get_policy_document(args):
    text = POLICIES.get(args["policy_id"])  # second check, in code
    if text is None:
        return fail(f"Unknown policy. Valid IDs: {', '.join(POLICIES)}")
    return ok(text)


# --- The other tools from the scenario ---------------------------------------
@tool("get_customer", "Looks up a customer by ID, such as C-100.", {"customer_id": str})
async def get_customer(args):
    found = CUSTOMERS.get(args["customer_id"])
    return ok(found) if found else fail("Customer not found. Ask for the ID again.")


@tool("lookup_order", "Looks up an order by ID, such as O-900.", {"order_id": str})
async def lookup_order(args):
    found = ORDERS.get(args["order_id"])
    return ok(found) if found else fail("Order not found. Ask for the ID again.")


@tool(
    "process_refund",
    "Refunds an order. Read refund_policy and look up the order first.",
    {"order_id": str, "amount": float},
)
async def process_refund(args):
    order = ORDERS.get(args["order_id"])
    if order is None:
        return fail("Order not found.")
    if not 0 < args["amount"] <= order["total"]:
        return fail(f"Amount must be above 0 and at most {order['total']}.")
    if args["amount"] > REFUND_LIMIT:
        return fail("Above the automatic limit. Use escalate_to_human.")
    return ok("Refund registered (sample: no money moved).")


@tool(
    "escalate_to_human",
    "Hands the case to a person. Use it when no policy covers the request, a "
    "limit is exceeded, or the customer asks for a person.",
    {"summary": str},
)
async def escalate_to_human(args):
    return ok("Case handed to a human agent.")


TOOLS = [get_policy_document, get_customer, lookup_order, process_refund, escalate_to_human]
support = create_sdk_mcp_server(name="support", version="1.0.0", tools=TOOLS)

options = ClaudeAgentOptions(
    mcp_servers={"support": support},
    tools=[],  # removes the built-ins, including WebFetch and WebSearch
    allowed_tools=[f"mcp__support__{t.name}" for t in TOOLS],  # pre-approves only
    system_prompt=(
        "You are a customer support agent. Base every policy answer on "
        "get_policy_document and name the policy you used."
    ),
    max_turns=10,
)


async def main():
    question = "My order is O-900. Can I still return the headphones?"
    async for message in query(prompt=question, options=options):
        if isinstance(message, AssistantMessage):
            for block in message.content:
                if isinstance(block, ToolUseBlock):
                    print(f"[tool] {block.name} {block.input}")
        elif isinstance(message, ResultMessage) and message.subtype == "success":
            print(message.result)


if __name__ == "__main__":
    asyncio.run(main())