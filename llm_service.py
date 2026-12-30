
from groq import Groq
from dotenv import load_dotenv
import os
import time

# Load environment variables
load_dotenv()

# Get API key
api_key = os.getenv("API_KEY")

# Initialize Groq client
client = Groq(api_key=api_key)

def generate_response(messages, use_tools=False):

    request_options = {
        "model": "openai/gpt-oss-120b",
        "messages": messages
    }

    if use_tools:
        from tools import available_tools

        request_options["tools"] = available_tools
        request_options["tool_choice"] = "auto"

    max_retries = 3

    for attempt in range(max_retries):

        try:
            response = client.chat.completions.create(
                **request_options
            )

            return response.choices[0].message

        except Exception as e:

            print(f"API request failed: {e}")

            if attempt < max_retries - 1:

                wait_time = 2 ** attempt

                print(
                    f"Retrying in {wait_time} seconds..."
                )

                time.sleep(wait_time)

            else:
                print("Maximum retry attempts reached.")

    return None


def stream_response(messages):

    try:
        stream = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=messages,
            stream=True
        )

        full_response = ""

        for chunk in stream:

            content = chunk.choices[0].delta.content

            if content:
                print(content, end="", flush=True)
                full_response += content

        print()

        return full_response

    except Exception as e:

        print(f"\nStreaming failed: {e}")

        return None


def stream_response_with_tools(messages, on_token=None, on_reset=None):

    from tools import available_tools

    max_retries = 3

    for attempt in range(max_retries):

        try:
            if on_reset:
                on_reset()
            stream = client.chat.completions.create(
                model="openai/gpt-oss-120b",
                messages=messages,
                tools=available_tools,
                tool_choice="auto",
                stream=True
            )

            full_content = ""
            collected_tool_calls = {}

            for chunk in stream:

                delta = chunk.choices[0].delta

                if delta.content:
                    if on_token:
                        on_token(delta.content)
                    else:
                        print(delta.content, end="", flush=True)
                    full_content += delta.content

                if delta.tool_calls:

                    for tool_call in delta.tool_calls:

                        index = tool_call.index

                        if index not in collected_tool_calls:
                            collected_tool_calls[index] = {
                                "id": "",
                                "type": "function",
                                "function": {
                                    "name": "",
                                    "arguments": ""
                                }
                            }

                        current_tool = collected_tool_calls[index]

                        if tool_call.id:
                            current_tool["id"] = tool_call.id

                        if tool_call.function.name:
                            current_tool["function"]["name"] += (
                                tool_call.function.name
                            )

                        if tool_call.function.arguments:
                            current_tool["function"]["arguments"] += (
                                tool_call.function.arguments
                            )

            print()

            return {
                "content": full_content,
                "tool_calls": list(collected_tool_calls.values())
            }

        except Exception as e:

            print(f"\nStreaming API failed: {e}")

            if attempt < max_retries - 1:

                wait_time = 2 ** attempt

                print(f"Retrying in {wait_time} seconds...")

                time.sleep(wait_time)

            else:
                print("Maximum retry attempts reached.")

    return None
