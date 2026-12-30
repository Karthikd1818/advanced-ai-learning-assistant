from llm_service import stream_response_with_tools
from tool_executor import execute_tool
from types import SimpleNamespace
import json

def run_agent(messages, on_token=None, on_reset=None, on_tool=None):

    max_rounds = 5

    for round_number in range(max_rounds):

        result = stream_response_with_tools(
            messages, on_token=on_token, on_reset=on_reset
        )

        if result is None:
            return "Sorry, the AI service is temporarily unavailable."

        content = result["content"]
        tool_calls = result["tool_calls"]

        # No tool calls: final answer received
        if not tool_calls:

            messages.append({
                "role": "assistant",
                "content": content
            })

            return content

        # Construct assistant message
        assistant_message = {
            "role": "assistant",
            "content": content or None,
            "tool_calls": tool_calls
        }

        messages.append(assistant_message)

        # Execute collected tools
        for tool in tool_calls:

            try:
                json.loads(tool["function"]["arguments"])

            except json.JSONDecodeError:
                return "Invalid or incomplete tool arguments."

            tool_call = SimpleNamespace(
                id=tool["id"],
                function=SimpleNamespace(
                    name=tool["function"]["name"],
                    arguments=tool["function"]["arguments"]
                )
            )

            if on_tool:
                on_tool(tool_call.function.name)
            result = execute_tool(tool_call)

            print(
                f"\n[Tool: {tool['function']['name']}] "
                f"Result: {result}"
            )

            messages.append({
                "role": "tool",
                "tool_call_id": tool["id"],
                "content": result
            })

    return "Maximum tool execution limit reached."
