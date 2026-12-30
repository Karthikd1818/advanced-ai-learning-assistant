
from conversation import initialize_conversation, add_message
from agent import run_agent

messages = initialize_conversation()

while True:

    user_input = input("\nYou: ")

    if not user_input.strip():
        print("Please enter a valid message.")
        continue

    if len(user_input) > 4000:
        print("Message is too long. Maximum 4000 characters.")
        continue

    if user_input.strip().lower() == "exit":
        print("Goodbye!")
        break

    add_message(messages, "user", user_input)

    print("\nAI:")

    response = run_agent(messages)

    print("\n", response)
