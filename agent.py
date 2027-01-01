
from llm_service import stream_response_with_tools
from tool_executor import execute_tool
from types import SimpleNamespace
from time import perf_counter
import json
import ast
import operator
import re


OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.Mod: operator.mod,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
}


def calculate_expression(expression):

    tree = ast.parse(expression, mode="eval")

    def calculate(node):

        if isinstance(node, ast.Expression):
            return calculate(node.body)

        if isinstance(node, ast.Constant):
            if isinstance(node.value, bool) or not isinstance(node.value, (int, float)):
                raise ValueError("Only numbers are allowed")
            return node.value

        if isinstance(node, ast.BinOp):
            operation = OPERATORS.get(type(node.op))

            if operation is None:
                raise ValueError("Unsupported operation")

            left = calculate(node.left)
            right = calculate(node.right)

            if isinstance(node.op, ast.Pow) and abs(right) > 10:
                raise ValueError("Exponent too large")

            return operation(left, right)

        if isinstance(node, ast.UnaryOp):
            operation = OPERATORS.get(type(node.op))

            if operation is None:
                raise ValueError("Unsupported operation")

            return operation(calculate(node.operand))

        raise ValueError("Invalid mathematical expression")

    result = calculate(tree)

    if isinstance(result, float) and not result.is_integer():
        return round(result, 8)

    if isinstance(result, float):
        return int(result)

    return result


def detect_simple_calculation(message):

    message = message.strip().lower()

    prefixes = [
        "calculate",
        "what is",
        "what's",
        "solve",
        "compute"
    ]

    for prefix in prefixes:
        if message.startswith(prefix):
            message = message[len(prefix):].strip()
            break

    if not re.fullmatch(r"[0-9+\-*/().%\s]+", message):
        return None

    if not re.search(r"[+*/%]", message) and not re.search(r"(?<!^)-", message):
        return None

    try:
        return calculate_expression(message)
    except Exception:
        return None


def run_agent(
    messages,
    on_token=None,
    on_reset=None,
    on_tool=None,
    on_tool_timing=None
):

    # FAST CALCULATOR PATH
    if messages:

        last_message = messages[-1]

        if last_message.get("role") == "user":

            start_time = perf_counter()

            expression_result = detect_simple_calculation(
                last_message.get("content", "")
            )

            if expression_result is not None:

                elapsed_ms = (perf_counter() - start_time) * 1000

                response = f"The result is {expression_result}."

                if on_reset:
                    on_reset()

                if on_tool:
                    on_tool("calculator")

                if on_tool_timing:
                    on_tool_timing("calculator", elapsed_ms)

                if on_token:
                    on_token(response)

                messages.append({
                    "role": "assistant",
                    "content": response
                })

                print(
                    f"\n[Fast Calculator] Result: {expression_result}"
                    f" | Execution time: {elapsed_ms:.3f} ms"
                )

                return response

    # NORMAL AGENT EXECUTION
    max_rounds = 5

    for round_number in range(max_rounds):

        result = stream_response_with_tools(
            messages,
            on_token=on_token,
            on_reset=on_reset
        )

        if result is None:
            return "Sorry, the AI service is temporarily unavailable."

        content = result["content"]
        tool_calls = result["tool_calls"]

        if not tool_calls:

            messages.append({
                "role": "assistant",
                "content": content
            })

            return content

        assistant_message = {
            "role": "assistant",
            "content": content or None,
            "tool_calls": tool_calls
        }

        messages.append(assistant_message)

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

            start_time = perf_counter()

            tool_result = execute_tool(tool_call)

            elapsed_ms = (perf_counter() - start_time) * 1000

            if on_tool_timing:
                on_tool_timing(
                    tool_call.function.name,
                    elapsed_ms
                )

            print(
                f"\n[Tool: {tool_call.function.name}] "
                f"Result: {tool_result} "
                f"| Execution time: {elapsed_ms:.3f} ms"
            )

            messages.append({
                "role": "tool",
                "tool_call_id": tool["id"],
                "content": tool_result
            })

    return "Maximum tool execution limit reached."
