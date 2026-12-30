
def initialize_conversation():

    return [
        {
            "role": "system",
            "content": (
                "You are a helpful AI learning assistant. "
                "Explain concepts in simple English. "
                "Use practical examples whenever possible."
            )
        }
    ]


def add_message(messages, role, content):

    messages.append({
        "role": role,
        "content": content
    })

    return messages
