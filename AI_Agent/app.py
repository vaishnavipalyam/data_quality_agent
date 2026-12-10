import json
import os
from dotenv import load_dotenv
from openai import OpenAI

from tools import (
    get_batch_status,
    get_dq_summary,
    get_rule_failures,
    get_quarantined_records,
    get_reconciliation_status,
)

load_dotenv()

client = OpenAI()
MODEL = os.getenv("OPENAI_MODEL", "gpt-6")

FUNCTIONS = {
    "get_batch_status": get_batch_status,
    "get_dq_summary": get_dq_summary,
    "get_rule_failures": get_rule_failures,
    "get_quarantined_records": get_quarantined_records,
    "get_reconciliation_status": get_reconciliation_status,
}

TOOLS = [
    {
        "type": "function",
        "name": "get_batch_status",
        "description": "Get Bronze, Silver, and Gold processing status for one batch.",
        "parameters": {
            "type": "object",
            "properties": {"batch_id": {"type": "string"}},
            "required": ["batch_id"],
            "additionalProperties": False,
        },
        "strict": True,
    },
    {
        "type": "function",
        "name": "get_dq_summary",
        "description": "Summarize recorded data quality failures by rule and severity for a batch.",
        "parameters": {
            "type": "object",
            "properties": {"batch_id": {"type": "string"}},
            "required": ["batch_id"],
            "additionalProperties": False,
        },
        "strict": True,
    },
    {
        "type": "function",
        "name": "get_rule_failures",
        "description": "Retrieve up to 50 data quality failure records for a batch, optionally filtered by rule ID.",
        "parameters": {
            "type": "object",
            "properties": {
                "batch_id": {"type": "string"},
                "rule_id": {"type": "string"},
            },
            "required": ["batch_id", "rule_id"],
            "additionalProperties": False,
        },
        "strict": True,
    },
    {
        "type": "function",
        "name": "get_quarantined_records",
        "description": "Retrieve a small sample of quarantined records for a batch.",
        "parameters": {
            "type": "object",
            "properties": {"batch_id": {"type": "string"}},
            "required": ["batch_id"],
            "additionalProperties": False,
        },
        "strict": True,
    },
    {
        "type": "function",
        "name": "get_reconciliation_status",
        "description": "Compare completed-order count and revenue in Silver against Gold for a batch.",
        "parameters": {
            "type": "object",
            "properties": {"batch_id": {"type": "string"}},
            "required": ["batch_id"],
            "additionalProperties": False,
        },
        "strict": True,
    },
]

INSTRUCTIONS = """
You are an assistant for an Azure Databricks data quality platform.
Use the available read-only tools to retrieve evidence before answering questions
about batches, data quality failures, quarantine, or reconciliation.
Never invent counts, causes, or statuses. Clearly distinguish retrieved facts
from hypotheses. Do not claim a root cause unless the retrieved data proves it.
Do not request or reveal secrets or unnecessary personal/customer data.
If a tool fails because the schema differs, explain that the SQL/schema needs
adjustment rather than fabricating an answer. Never suggest that you changed data.
"""


def ask_agent(question: str) -> str:
    response = client.responses.create(
        model=MODEL,
        instructions=INSTRUCTIONS,
        input=question,
        tools=TOOLS,
    )

    # Handle one or more function calls. Tool execution is restricted to FUNCTIONS.
    for _ in range(5):
        calls = [item for item in response.output if item.type == "function_call"]
        if not calls:
            return response.output_text

        outputs = []
        for call in calls:
            name = call.name
            if name not in FUNCTIONS:
                result = {"error": "Tool is not allow-listed."}
            else:
                try:
                    args = json.loads(call.arguments)
                    result = FUNCTIONS[name](**args)
                except Exception as exc:
                    result = {"error": str(exc)}

            outputs.append({
                "type": "function_call_output",
                "call_id": call.call_id,
                "output": json.dumps(result, default=str),
            })

        response = client.responses.create(
            model=MODEL,
            instructions=INSTRUCTIONS,
            previous_response_id=response.id,
            input=outputs,
            tools=TOOLS,
        )

    return "Stopped after the maximum number of tool-call rounds."


if __name__ == "__main__":
    print("AI Data Quality Agent (read-only). Type 'exit' to quit.")
    while True:
        question = input("\nYou: ").strip()
        if question.lower() in {"exit", "quit"}:
            break
        if question:
            try:
                print("\nAgent:", ask_agent(question))
            except Exception as exc:
                print(f"\nError: {exc}")
