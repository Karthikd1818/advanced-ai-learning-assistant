
from conversation import initialize_conversation
from llm_service import stream_response_with_tools

messages = initialize_conversation()

messages.append({
    "role": "user",
    "content": "Calculate 10 + 20"
})

print("\nAI:")

result = stream_response_with_tools(messages)

if result is not None:

    print("\nCollected tool calls:")

    for tool in result["tool_calls"]:
        print("Tool name:", tool["function"]["name"])
        print("Arguments:", tool["function"]["arguments"])
