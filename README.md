# 🤖 Advanced AI Learning Assistant

An AI-powered learning assistant built using **Python, Groq LLM, and Streamlit**. This project demonstrates how to build an LLM-powered application with conversational memory, streaming responses, and tool calling.

## 🚀 Features

- **AI-powered conversations:** Interact with an LLM using natural language.
- **Multi-turn conversations:** Maintain chat history across multiple messages.
- **Streaming responses:** Display AI responses as they are generated.
- **Tool calling:** Allow the AI to invoke Python functions when required.
- **Multiple calculator tools:** Addition, subtraction, multiplication, and division.
- **Error handling:** Handle API failures and invalid tool execution.
- **Interactive UI:** Chat with the assistant through a Streamlit interface.

## 🛠️ Tech Stack

- Python
- Groq API
- OpenAI-compatible Chat Completions API
- Streamlit
- python-dotenv

## 🏗️ Project Structure

```text
advanced-ai-learning-assistant/
│
├── app.py
├── main.py
├── agent.py
├── llm_service.py
├── conversation.py
├── tools.py
├── tool_executor.py
├── requirements.txt
├── test_chat_agent.py
├── test_streaming_tools.py
├── .gitignore
└── README.md
```

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/Karthikd1818/advanced-ai-learning-assistant.git
```

### 2. Navigate to the project directory

```bash
cd advanced-ai-learning-assistant
```

### 3. Create a virtual environment

```bash
python -m venv venv
```

Activate it:

**Windows:**
```bash
venv\Scripts\activate
```

**macOS / Linux:**
```bash
source venv/bin/activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure the Groq API key

Create a `.env` file in the project root directory.

Add your API key:

```env
API_KEY=your_groq_api_key
```

Get your API key from [Groq Console](https://console.groq.com/).

**Important:** Never upload your `.env` file or expose your API key publicly.

### 6. Run the application

```bash
streamlit run app.py
```

The application will open in your browser.

## 🖥️ Application Screenshots

### Chatbot Interface

![Chatbot Interface](screenshots/home.png)

### AI Conversation and Tool Calling

![Tool Calling Demo](screenshots/tool-calling.png)

![Tool calling Demo 2](screenshots/tool-calling2.png)

*Add your screenshots inside a folder named `screenshots` and use the filenames shown above.*

## 🧠 How It Works

The application follows an agent-based architecture:

1. The user submits a question through the Streamlit interface.
2. The agent sends the conversation to the Groq LLM.
3. The LLM generates a response or requests a tool.
4. The tool executor identifies and executes the requested Python function.
5. The tool result is returned to the LLM.
6. The assistant generates the final response and displays it to the user.

## 🔧 Available Tools

| Tool | Description |
|---|---|
| Addition | Adds two numbers |
| Subtraction | Subtracts two numbers |
| Multiplication | Multiplies two numbers |
| Division | Divides two numbers with zero-division protection |

## 🎯 Learning Objectives

This project helped me explore and implement:

- LLM API integration
- Prompt and conversation management
- Multi-turn chatbot development
- Streaming LLM responses
- Function and tool calling
- Tool execution and validation
- Agent-based application architecture
- Building an interactive AI application with Streamlit

## 🔮 Future Improvements

- Integrate external APIs as additional tools.
- Add Retrieval-Augmented Generation (RAG).
- Improve conversation persistence.
- Deploy the application for public access.

## 👨‍💻 Author

**Karthik D**

- GitHub: [Karthikd1818](https://github.com/Karthikd1818)
- LinkedIn: [Karthik](https://www.linkedin.com/in/karthik02052005/)

---

⭐ If you find this project interesting, feel free to explore the repository and share your feedback!