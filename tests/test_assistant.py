from finance_assistant.assistant import FinanceAssistant


class FakeClient:
    """Mimics Bedrock: first asks for a tool, then returns a final answer."""

    def __init__(self):
        self.calls = 0

    def converse(self, **kwargs):
        self.calls += 1
        if self.calls == 1:
            return {"stopReason": "tool_use", "output": {"message": {
                "role": "assistant",
                "content": [{"toolUse": {"toolUseId": "t1", "name": "budget_50_30_20",
                                         "input": {"monthly_income": 50000}}}]}}}
        return {"stopReason": "end_turn", "output": {"message": {
            "role": "assistant", "content": [{"text": "Save 10000."}]}}}


def test_tool_loop_returns_final_text():
    bot = FinanceAssistant(client=FakeClient(), model_id="test-model")
    assert bot.ask("Budget for 50000?") == "Save 10000."
    tool_msg = bot.messages[2]["content"][0]["toolResult"]
    assert tool_msg["content"][0]["json"]["savings"] == 10000.0
