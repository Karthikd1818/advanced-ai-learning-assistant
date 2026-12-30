import os
import unittest
from unittest.mock import patch

os.environ.setdefault("API_KEY", "test-only")

from agent import run_agent
from conversation import initialize_conversation


class AgentTests(unittest.TestCase):
    @patch("agent.stream_response_with_tools")
    def test_tool_then_answer_preserves_history(self, stream):
        stream.side_effect = [
            {"content": "", "tool_calls": [{
                "id": "call_1", "type": "function",
                "function": {"name": "add", "arguments": '{"a": 10, "b": 20}'}
            }]},
            {"content": "The result is 30.", "tool_calls": []},
        ]
        messages = initialize_conversation()
        messages.append({"role": "user", "content": "Add 10 and 20"})
        tokens = []
        tools = []
        answer = run_agent(messages, on_token=tokens.append, on_tool=tools.append)
        self.assertEqual(answer, "The result is 30.")
        self.assertEqual(tools, ["add"])
        self.assertEqual(messages[-2]["content"], "30")
        self.assertEqual(messages[-1]["content"], answer)
        self.assertIsNotNone(stream.call_args.kwargs["on_token"])

    @patch("agent.stream_response_with_tools", return_value=None)
    def test_unavailable_service(self, stream):
        messages = initialize_conversation()
        self.assertIn("unavailable", run_agent(messages))
        self.assertEqual(len(messages), 1)


if __name__ == "__main__":
    unittest.main()
