"""Command-line chat for the Bedrock Finance Assistant."""
from botocore.exceptions import BotoCoreError, ClientError

from finance_assistant.assistant import FinanceAssistant


def main() -> None:
    assistant = FinanceAssistant()
    print("Bedrock Finance Assistant (general information, not financial advice)")
    print("Type 'exit' to quit.\n")

    while True:
        try:
            text = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if text.lower() in {"exit", "quit"}:
            break
        if not text:
            continue
        try:
            print(f"\nAssistant: {assistant.ask(text)}\n")
        except (ClientError, BotoCoreError) as err:
            print(f"\nAWS error: {err}\nCheck credentials, region and model access.\n")


if __name__ == "__main__":
    main()
