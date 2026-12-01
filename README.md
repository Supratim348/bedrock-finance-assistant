# Bedrock Finance Assistant

A command-line personal-finance assistant powered by **Amazon Bedrock**. It explains finance concepts in simple language and uses **tool calling** so calculations (compound interest, loan EMI, budgeting) are computed by tested Python code instead of being guessed by the model.

> Educational project. Provides general information only, not financial, tax or investment advice.

## Features
- Conversational Q&A about saving, investing basics, loans and budgeting
- Tool use via the Bedrock Converse API: the model calls `compound_interest`, `loan_emi` and `budget_50_30_20`
- Multi-turn memory within a session
- Config through environment variables; no secrets in code
- Unit tests, including a mocked Bedrock client (no AWS needed to run them)

## Architecture
```
User -> main.py (CLI) -> FinanceAssistant -> Bedrock Converse API
                               ^                    |
                               |                    v  (stopReason = tool_use)
                         tool results  <--  calculators.py
```
1. The user's message is sent to the model along with the tool definitions.
2. If the model requests a tool, the code runs it and sends the result back.
3. The loop repeats until the model returns a final text answer.

## Tech Stack
Python | AWS Bedrock (Converse API) | boto3 | pytest

## Setup
**Prerequisites:** Python 3.10+, an AWS account, [AWS CLI](https://aws.amazon.com/cli/) configured (`aws configure`), model access enabled in the Bedrock console, and IAM permission for `bedrock:InvokeModel`.

```bash
git clone https://github.com/Supratim348/bedrock-finance-assistant.git
cd bedrock-finance-assistant
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env     # then set AWS_REGION and BEDROCK_MODEL_ID
python main.py
```

## Example prompts
- "What is the difference between a stock and a mutual fund?"
- "If I invest 50,000 at 8% for 10 years, what do I end up with?"
- "What is the EMI on a 5 lakh loan at 11% for 36 months?"
- "Help me budget a monthly income of 40,000."

## Tests
```bash
pytest
```

## Project Structure
```
|-- main.py                       # CLI chat loop
|-- finance_assistant/
|   |-- assistant.py              # Bedrock client, tool-use loop, system prompt
|   |-- calculators.py            # finance calculation tools
|   `-- config.py                 # environment configuration
|-- tests/                        # unit tests (mocked Bedrock client)
|-- .env.example
`-- requirements.txt
```

## Roadmap
- [ ] Streamlit web interface
- [ ] Knowledge base (RAG) over personal-finance guides
- [ ] Bedrock Guardrails for safety filtering
- [ ] Expense tracking from CSV uploads
- [ ] Deploy as an AWS Lambda + API Gateway service

## Disclaimer
This tool is for learning and general information. Always consult a qualified professional before making financial decisions.
