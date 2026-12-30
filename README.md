# AI Learning Assistant

A simple Streamlit chatbot for learning concepts and performing calculations. It streams responses from Groq, runs calculator tools when needed, and remembers the current conversation.

The interface includes a dark theme, a welcome screen with question categories, a session sidebar, and a live calculator activity indicator. Choose a category and enter your own topic or calculation before sending.

## Run locally

1. Create and activate a Python virtual environment.

   ```powershell
   python -m venv myvenv
   .\myvenv\Scripts\Activate.ps1
   ```

2. Install dependencies.

   ```powershell
   python -m pip install -r requirements.txt
   ```

3. Create a `.env` file in the project folder with your Groq API key.

   ```dotenv
   API_KEY=your_groq_api_key
   ```

4. Start the chat interface.

   ```powershell
   python -m streamlit run app.py
   ```

The existing terminal interface is also available with `python main.py`.

## Try it

- Explain gradient descent with a simple example.
- Calculate 24 × 17.
- Divide that result by 3.

Use **New chat** to clear the current conversation. Chat history lasts for the current Streamlit session.

## How it works

`app.py` displays the chat. `agent.py` coordinates streamed Groq responses and calculator calls. `llm_service.py` handles Groq requests, while `tools.py` and `tool_executor.py` define and run the calculator operations. `conversation.py` initializes conversation history.
