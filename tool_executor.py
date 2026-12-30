import json
from tools import tool_registry

def execute_tool(tool_call):

    try:
        tool_name = tool_call.function.name

        arguments = json.loads(
            tool_call.function.arguments
        )

        # Check whether tool exists
        if tool_name not in tool_registry:
            raise ValueError(f"Unknown tool: {tool_name}")

        # Check arguments are a dictionary
        if not isinstance(arguments, dict):
            raise ValueError("Arguments must be a dictionary")

        # Check required arguments
        required_arguments = ["a", "b"]

        for arg in required_arguments:
            if arg not in arguments:
                raise ValueError(f"Missing argument: {arg}")

        # Check unexpected arguments
        if set(arguments.keys()) != set(required_arguments):
            raise ValueError("Unexpected arguments provided")

        # Check data types
        for value in arguments.values():
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise ValueError("Arguments must be numbers")

        function = tool_registry[tool_name]

        result = function(**arguments)

        return str(result)

    except Exception as e:
        return f"Tool execution failed: {str(e)}"