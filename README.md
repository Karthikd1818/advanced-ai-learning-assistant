# AI Learning Assistant 2.0 🤖

An intelligent AI-powered learning assistant built using **React, Tailwind CSS, FastAPI, and Python**.

AI Learning Assistant 2.0 combines conversational AI, tool execution, mathematical calculations, real-time weather information, and multilingual voice interaction in a modern chatbot interface.

The project integrates a Python-based AI engine with a React frontend through a FastAPI backend.

## 📸 Project Preview

<!-- Add your project screenshot here -->
![AI Learning Assistant 2.0](screenshots/project-preview.png)

![Tool Calling](screenshots/Tool_calling.png)

![External_API_calling](screenshots/External_weather_api.png)

![Available Languages](screenshots/Available_languages.png)

![English chat](screenshots/English_chat.png)

![Tamil chat](screenshots/Tamil_chat.png)

## ✨ Features

- **AI-Powered Chatbot:** Interact with an AI assistant using natural language.
- **LLM Integration:** Generate intelligent responses using Groq.
- **Tool Calling:** Automatically execute supported tools based on user requests.
- **Smart Calculator:** Perform mathematical calculations using a secure Python AST-based expression evaluator.
- **Weather Information:** Retrieve weather information using the Open-Meteo API.
- **Voice Assistant:** Convert spoken input into text using local TinyASR models.
- **Multilingual Speech Recognition:** Supports English and Tamil voice input.
- **Execution Time Tracking:** Display individual tool execution times in the chat interface.
- **Modern User Interface:** Responsive chatbot interface built with React and Tailwind CSS.
- **Conversation History:** Maintain conversational context across messages.

## 🏗️ System Architecture

The application follows a frontend-backend architecture:

```text
             USER
               |
               v
       React Frontend
        (Tailwind CSS)
               |
               v
         FastAPI Backend
               |
               v
       Python AI Engine
               |
       +-------+-------+
       |       |       |
       v       v       v
      LLM   Calculator Weather
       |
       v
    Tool Executor

Voice Input
     |
     v
  TinyASR
     |
     v
 Transcribed Text
     |
     v
  AI Assistant
```

## 🛠️ Technologies Used

### Frontend
- React
- JavaScript
- Tailwind CSS
- Vite
- Lucide React

### Backend
- Python
- FastAPI
- Uvicorn
- Pydantic

### AI & Machine Learning
- Groq API
- Large Language Models (LLMs)
- Function Calling / Tool Calling
- TinyASR
- Python AST

### External Services
- Open-Meteo Weather API

## 📂 Project Structure

```text
advanced_ai_learning_assistant/
│
├── backend/
│   └── main.py
│
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   └── lib/
│   │       └── api.js
│   ├── package.json
│   └── vite.config.js
│
├── tinyasr/
│
├── agent.py
├── llm_service.py
├── conversation.py
├── tools.py
├── tool_executor.py
├── weather_api.py
├── tinyasr_engine.py
│
├── .env.example
├── .gitignore
└── README.md
```

## ⚙️ Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/advanced-ai-learning-assistant.git

cd advanced-ai-learning-assistant
```

### 2. Create a Python Virtual Environment

```bash
python -m venv myvenv
```

Activate it on Windows:

```bash
myvenv\Scripts\activate
```

### 3. Install Backend Dependencies

```bash
python -m pip install -r backend/requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root:

```env
API_KEY=your_groq_api_key
```

Never commit your actual API key or `.env` file to GitHub.

### 5. Start the Backend

From the project root:

```bash
python -m uvicorn backend.main:app --reload
```

Backend URL:

```text
http://127.0.0.1:8000
```

API documentation:

```text
http://127.0.0.1:8000/docs
```

### 6. Install Frontend Dependencies

Open another terminal:

```bash
cd frontend
npm install
```

### 7. Start the Frontend

```bash
npm run dev
```

Open the application:

```text
http://localhost:5173
```

## 🔌 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/health` | Check backend status |
| POST | `/api/chat` | Send messages to the AI assistant |
| POST | `/api/transcribe` | Convert voice recordings into text |

## 🎯 What I Learned

Through this project, I explored and implemented:

- Integrating LLMs into Python applications.
- Building AI agents with tool-calling capabilities.
- Designing and executing tools using Python.
- Connecting React applications with FastAPI.
- Developing REST APIs.
- Implementing voice input and speech recognition.
- Managing asynchronous frontend interactions.
- Integrating external APIs.
- Measuring tool execution performance.
- Building a complete AI application with a modern frontend.

## 🔮 Future Scope

This project represents my practical exploration of LLM engineering and agentic AI development.

## 👨‍💻 Author

**Karthik D**

B.Tech Information Technology

- GitHub: https://github.com/Karthikd1818
- LinkedIn: https://linkedin.com/in/karthik02052005

---

⭐ If you find this project interesting, consider giving the repository a star!