"""Finance assistant built on the Amazon Bedrock Converse API with tool use."""
import boto3

from . import calculators
from .config import AWS_REGION, MAX_TOKENS, MODEL_ID, TEMPERATURE

SYSTEM_PROMPT = [{
    "text": (
        "You are a friendly personal-finance assistant for education. "
        "Explain concepts clearly in simple language. When a question needs a "
        "calculation (compound interest, loan EMI, budgeting), call the matching "
        "tool instead of doing the math yourself. You provide general information "
        "only, not personalised financial, tax or investment advice; remind users "
        "to consult a qualified professional for important decisions. "
        "Ask for missing numbers rather than assuming them."
    )
}]

TOOL_FUNCTIONS = {
    "compound_interest": calculators.compound_interest,
    "loan_emi": calculators.loan_emi,
    "budget_50_30_20": calculators.budget_50_30_20,
}


def _spec(name, description, properties, required):
    return {"toolSpec": {
        "name": name,
        "description": description,
        "inputSchema": {"json": {"type": "object", "properties": properties,
                                 "required": required}},
    }}


TOOL_CONFIG = {"tools": [
    _spec("compound_interest",
          "Future value and interest earned on an investment with compounding.",
          {"principal": {"type": "number"},
           "annual_rate_pct": {"type": "number", "description": "Annual rate in percent"},
           "years": {"type": "number"},
           "compounds_per_year": {"type": "integer", "description": "Default 12"}},
          ["principal", "annual_rate_pct", "years"]),
    _spec("loan_emi",
          "Monthly EMI, total payment and total interest for a loan.",
          {"principal": {"type": "number"},
           "annual_rate_pct": {"type": "number", "description": "Annual rate in percent"},
           "months": {"type": "integer", "description": "Loan tenure in months"}},
          ["principal", "annual_rate_pct", "months"]),
    _spec("budget_50_30_20",
          "Split monthly income using the 50/30/20 budgeting rule.",
          {"monthly_income": {"type": "number"}},
          ["monthly_income"]),
]}


class FinanceAssistant:
    def __init__(self, client=None, model_id: str = MODEL_ID):
        if not model_id:
            raise RuntimeError(
                "BEDROCK_MODEL_ID is not set. Copy .env.example to .env and set it."
            )
        self.model_id = model_id
        self.client = client or boto3.client("bedrock-runtime", region_name=AWS_REGION)
        self.messages = []

    def ask(self, user_text: str, max_tool_rounds: int = 5) -> str:
        """Send a message, run any requested tools, return the final answer."""
        self.messages.append({"role": "user", "content": [{"text": user_text}]})

        for _ in range(max_tool_rounds):
            response = self.client.converse(
                modelId=self.model_id,
                messages=self.messages,
                system=SYSTEM_PROMPT,
                toolConfig=TOOL_CONFIG,
                inferenceConfig={"maxTokens": MAX_TOKENS, "temperature": TEMPERATURE},
            )
            message = response["output"]["message"]
            self.messages.append(message)

            if response["stopReason"] != "tool_use":
                return "".join(b.get("text", "") for b in message["content"])

            results = [self._run_tool(b["toolUse"])
                       for b in message["content"] if "toolUse" in b]
            self.messages.append({"role": "user", "content": results})

        return "Sorry, I couldn't complete that request. Please try rephrasing."

    @staticmethod
    def _run_tool(tool_use: dict) -> dict:
        try:
            result = TOOL_FUNCTIONS[tool_use["name"]](**tool_use["input"])
            content = {"toolResult": {"toolUseId": tool_use["toolUseId"],
                                      "content": [{"json": result}]}}
        except Exception as exc:  # report the problem back to the model
            content = {"toolResult": {"toolUseId": tool_use["toolUseId"],
                                      "content": [{"text": f"Error: {exc}"}],
                                      "status": "error"}}
        return content
