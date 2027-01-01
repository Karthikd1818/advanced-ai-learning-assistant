
import json
from tools import tool_registry


# Define expected arguments for each tool
tool_arguments = {
    "add": ["a", "b"],
    "subtract": ["a", "b"],
    "multiply": ["a", "b"],
    "divide": ["a", "b"],
    "get_weather": ["city"]
}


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

        # Get expected arguments for selected tool
        required_arguments = tool_arguments[tool_name]

        # Check missing arguments
        for arg in required_arguments:
            if arg not in arguments:
                raise ValueError(f"Missing argument: {arg}")

        # Check unexpected arguments
        if set(arguments.keys()) != set(required_arguments):
            raise ValueError("Unexpected arguments provided")

        # Validate calculator arguments
        if tool_name in ["add", "subtract", "multiply", "divide"]:

            for value in arguments.values():

                if isinstance(value, bool) or not isinstance(value, (int, float)):
                    raise ValueError("Arguments must be numbers")

        # Validate weather argument
        elif tool_name == "get_weather":

            if not isinstance(arguments["city"], str):
                raise ValueError("City must be a string")

            if not arguments["city"].strip():
                raise ValueError("City cannot be empty")

        # Execute selected tool
        function = tool_registry[tool_name]

        result = function(**arguments)

        return str(result)

    except Exception as e:
        return f"Tool execution failed: {str(e)}"
