# Full Stack AI Chatbot

A full-stack AI chatbot application built using **React, FastAPI, and Groq LLM API**. It allows users to interact with an AI assistant through a responsive web interface and maintains chat history using SQLite.

## Features

- AI-powered conversations using Groq LLM.
- React-based interactive frontend.
- FastAPI backend for handling API requests.
- SQLite database for storing chat history.
- Markdown-formatted AI responses.
- New Chat functionality.
- REST API integration between frontend and backend.

## Screenshots

### 1. Home Screen
![Home Screen](screenshots/01-home.png)

### 2. Chat Conversation
![Chat Conversation](screenshots/02-chat-conversation.png)

### 3. Code Response
![Code Response](screenshots/03-code-response.png)

### 4. Chat History
![Chat History](screenshots/04-chat-history.png)

### 5. API Documentation
![API Documentation](screenshots/05-api-docs.png)


## Tech Stack

| Layer | Technology |
|---|---|
| Frontend | React, Vite |
| Backend | Python, FastAPI |
| LLM | Groq API |
| Database | SQLite |
| ORM | SQLAlchemy |
| API Communication | REST API |

## LLM Configuration

- Provider: Groq
- Model: openai/gpt-oss-20b
- API Integration: Groq Python SDK

## Project Structure

```text
Full-Stack-AI-Chatbot/
│
├── backend/
│   ├── main.py
│   ├── database.py
│   ├── models.py
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── App.css
│   │   ├── index.css
│   │   └── main.jsx
│   ├── package.json
│   └── vite.config.js
│
├── screenshots/
│   ├── 01-home.png
│   ├── 02-chat-conversation.png
│   ├── 03-code-response.png
│   ├── 04-chat-history.png
│   └── 05-api-docs.png
│
├── .gitignore
└── README.md
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/mhmdyousuf/Full-Stack-AI-Chatbot.git
cd Full-Stack-AI-Chatbot
```

### 2. Backend Setup

Navigate to the backend directory:

```bash
cd backend
```

Create a virtual environment:

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

### 3. Configure Environment Variables

Create a `.env` file inside the `backend` directory:

```env
GROQ_API_KEY=your_groq_api_key
```

Get your API key from [Groq Console](https://console.groq.com/).


### 4. Start the Backend

From the backend directory:

```bash
uvicorn main:app --reload
```

Backend URL:

```text
http://127.0.0.1:8000
```

API Documentation:

```text
http://127.0.0.1:8000/docs
```

### 5. Frontend Setup

Open a separate terminal:

```bash
cd frontend
npm install
npm run dev
```

Frontend URL:

```text
http://localhost:5173
```

## API Endpoint

### POST `/api/chat`

Accepts a user message and returns an AI-generated response.

**Request:**

```json
{
  "message": "Hello, how are you?"
}
```

**Response:**

```json
{
  "reply": "Hello! How can I help you today?"
}
```

## Architecture

```text
User
  |
  v
React Frontend
  |
  v
FastAPI Backend
  |
  v
Groq LLM API
  |
  v
AI Response
  |
  v
React Frontend
```

SQLite is used to store chat history.

## Future Improvements

- User authentication.
- Streaming AI responses.
- Deployment to cloud platforms.
- Improved error handling.
- Chat history management.

## Author

**Mohamed Yousuf**

GitHub: [@mhmdyousuf](https://github.com/mhmdyousuf)

---

*Built as a Full Stack AI Development project.*