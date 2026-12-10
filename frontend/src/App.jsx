
import { useState, useEffect } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import "./App.css";

const API_URL = "http://127.0.0.1:8000";

const welcomeMessage = {
  role: "assistant",
  content: "Hello! 👋 I'm your AI assistant. How can I help you today?",
};

function App() {
  const [messages, setMessages] = useState([welcomeMessage]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);

  const [chatId, setChatId] = useState(null);
  const [chatHistory, setChatHistory] = useState([]);

  // Load latest 10 chats
  const loadChatHistory = async () => {
    try {
      const response = await fetch(`${API_URL}/api/chats`);

      if (!response.ok) {
        throw new Error("Unable to load chat history");
      }

      const data = await response.json();
      setChatHistory(data);
    } catch (error) {
      console.error("History error:", error);
    }
  };

  // Load history when application starts
  useEffect(() => {
    loadChatHistory();
  }, []);

  // Start a new conversation
  const handleNewChat = () => {
    setMessages([welcomeMessage]);
    setChatId(null);
    setInput("");
  };

  // Open an existing conversation
  const handleOpenChat = async (id) => {
    if (loading) return;

    try {
      const response = await fetch(`${API_URL}/api/chats/${id}`);

      if (!response.ok) {
        throw new Error("Unable to open conversation");
      }

      const data = await response.json();

      setChatId(data.id);
      setMessages(data.messages);
      setInput("");
    } catch (error) {
      alert(error.message);
    }
  };

  // Send message to AI
  const handleSubmit = async (e) => {
    e.preventDefault();

    if (!input.trim() || loading) return;

    const currentInput = input.trim();

    setMessages((prev) => [
      ...prev,
      { role: "user", content: currentInput },
    ]);

    setInput("");
    setLoading(true);

    try {
      const response = await fetch(`${API_URL}/api/chat`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          message: currentInput,
          chat_id: chatId,
        }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Something went wrong");
      }

      // Store conversation ID
      setChatId(data.chat_id);

      // Display AI response
      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          content: data.reply,
        },
      ]);

      // Refresh sidebar history
      await loadChatHistory();

    } catch (error) {
      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          content: `Error: ${error.message}`,
        },
      ]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="app">

      {/* Sidebar */}
      <aside className="sidebar">

        <h2>🤖 AI Chatbot</h2>

        <button
          className="new-chat"
          onClick={handleNewChat}
          disabled={loading}
        >
          + New Chat
        </button>

        <p className="sidebar-label">
          Your AI Assistant
        </p>

        <p className="sidebar-description">
          Ask questions and get intelligent answers.
        </p>

        <div className="chat-history">
          <h4>Recent Chats</h4>

          {chatHistory.length === 0 ? (
            <p className="sidebar-description">
              No chat history yet.
            </p>
          ) : (
            chatHistory.map((chat) => (
              <button
                key={chat.id}
                className={`history-item ${
                  chatId === chat.id ? "active" : ""
                }`}
                onClick={() => handleOpenChat(chat.id)}
                disabled={loading}
                title={chat.title}
              >
                💬 {chat.title}
              </button>
            ))
          )}
        </div>

      </aside>

      {/* Main Chat */}
      <main className="chat-container">

        <header className="chat-header">
          <h3>AI Assistant</h3>
          <span className="status">● Online</span>
        </header>

        <section className="messages">

          {messages.map((message, index) => (
            <div
              key={index}
              className={`message ${message.role}`}
            >
              <div className="message-content">

                {message.role === "assistant" ? (
                  <ReactMarkdown remarkPlugins={[remarkGfm]}>
                    {message.content}
                  </ReactMarkdown>
                ) : (
                  message.content
                )}

              </div>
            </div>
          ))}

          {loading && (
            <div className="message assistant">
              <div className="message-content">
                Thinking...
              </div>
            </div>
          )}

        </section>

        {/* Input */}
        <form
          className="input-area"
          onSubmit={handleSubmit}
        >

          <input
            type="text"
            placeholder="Ask me anything..."
            value={input}
            onChange={(e) => setInput(e.target.value)}
            disabled={loading}
          />

          <button type="submit" disabled={loading}>
            {loading ? "Wait..." : "Send ➤"}
          </button>

        </form>

      </main>
    </div>
  );
}

export default App;
