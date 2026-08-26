import React, { useState, useRef, useEffect } from 'react';
import ReactMarkdown from 'react-markdown';

function ChatBot({ profile, recommendations }) {
  const [messages, setMessages] = useState([
    {
      id: 1,
      role: 'bot',
      text: "Hi! I'm your compliance expert. Ask me anything about the services you need.",
      timestamp: new Date()
    }
  ]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const handleSendMessage = async (e) => {
    e.preventDefault();

    if (!input.trim()) {
      return;
    }

    // Add user message
    const userMessage = {
      id: messages.length + 1,
      role: 'user',
      text: input,
      timestamp: new Date()
    };

    setMessages(prev => [...prev, userMessage]);
    setInput('');
    setLoading(true);

    try {
      // Call bot Lambda function
      const response = await fetch(
        process.env.REACT_APP_BOT_URL || 'https://api.example.com/bot',
        {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
          },
          body: JSON.stringify({
            question: input,
            profile: profile,
            recommendations: recommendations
          }),
        }
      );

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();

      if (!data.success) {
        throw new Error(data.error || 'Failed to get response');
      }

      // Add bot response
      const botMessage = {
        id: messages.length + 2,
        role: 'bot',
        text: data.answer,
        timestamp: new Date(),
        sources: data.sources
      };

      setMessages(prev => [...prev, botMessage]);
    } catch (err) {
      const errorMessage = {
        id: messages.length + 2,
        role: 'bot',
        text: `Sorry, I encountered an error: ${err.message}. Please try again.`,
        timestamp: new Date()
      };

      setMessages(prev => [...prev, errorMessage]);
      console.error('Error:', err);
    } finally {
      setLoading(false);
    }
  };

  const formatTime = (date) => {
    return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
  };

  return (
    <div className="chatbot">
      <div className="chatbot-header">
        <h3>Ask Our Compliance Expert</h3>
      </div>

      <div className="chat-messages">
        {messages.map((message) => (
          <div
            key={message.id}
            className={`message ${message.role === 'user' ? 'user-message' : 'bot-message'}`}
          >
            <div className="message-content">
              {message.role === 'user' ? (
                <p>{message.text}</p>
              ) : (
                <ReactMarkdown>{message.text}</ReactMarkdown>
              )}
              
              {message.sources && message.sources.length > 0 && (
                <div className="message-sources">
                  <strong>Related services:</strong>
                  <ul>
                    {message.sources.map((source) => (
                      <li key={source.service_id}>{source.service_name}</li>
                    ))}
                  </ul>
                </div>
              )}
            </div>
            <span className="message-time">{formatTime(message.timestamp)}</span>
          </div>
        ))}

        {loading && (
          <div className="message bot-message">
            <div className="message-content">
              <p className="typing-indicator">
                <span></span><span></span><span></span>
              </p>
            </div>
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      <form className="chat-input-form" onSubmit={handleSendMessage}>
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Ask me about any service..."
          className="chat-input"
          disabled={loading}
          maxLength="500"
        />
        <button
          type="submit"
          disabled={loading || !input.trim()}
          className="chat-send-btn"
        >
          {loading ? '...' : 'Send'}
        </button>
      </form>

      <div className="chatbot-tips">
        <p className="tip-text">
          💡 Try asking: "Do I need Form 2290?" or "What's the deadline for CARB?"
        </p>
      </div>
    </div>
  );
}

export default ChatBot;