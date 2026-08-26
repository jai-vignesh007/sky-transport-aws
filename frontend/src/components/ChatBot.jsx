import React, { useState, useEffect, useRef } from 'react';
import ReactMarkdown from 'react-markdown';
import './ChatBot.css';

export default function ChatBot({ recommendations, profile }) {
  const [messages, setMessages] = useState([
    { role: 'assistant', content: "Hi! I'm your compliance expert. Ask me anything about the services you need." }
  ]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    setTimeout(() => {
      messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
    }, 0);
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const handleSend = async () => {
    if (!input.trim()) return;

    const userMessage = input;
    setInput('');
    setMessages(prev => [...prev, { role: 'user', content: userMessage }]);
    setLoading(true);

    try {
      const response = await fetch(
        process.env.REACT_APP_BOT_URL || '/api/bot',
        {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            question: userMessage,
            profile: profile || {},
            recommendations: recommendations || []
          })
        }
      );

      const data = await response.json();
      if (data.success) {
        setMessages(prev => [...prev, { role: 'assistant', content: data.answer }]);
      } else {
        setMessages(prev => [...prev, { role: 'assistant', content: `Error: ${data.error || 'Unknown error'}` }]);
      }
    } catch (error) {
      setMessages(prev => [...prev, { role: 'assistant', content: `Error: ${error.message}` }]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="chatbot-wrapper">
      <div className="chatbot-panel">
        <div className="chatbot-header">
          <span>Compliance Expert</span>
        </div>
        
        <div className="chatbot-body">
          <div className="messages-container">
            {messages.map((msg, idx) => (
              <div key={idx} className={`message message-${msg.role}`}>
                <div className="message-content">
                  <ReactMarkdown>{msg.content}</ReactMarkdown>
                </div>
              </div>
            ))}
            <div ref={messagesEndRef} style={{ height: 0 }} />
          </div>
        </div>

        <div className="chatbot-footer">
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyPress={(e) => {
              if (e.key === 'Enter' && !loading) {
                handleSend();
              }
            }}
            placeholder="Ask a question..."
            disabled={loading}
            className="input-field"
          />
          <button 
            onClick={handleSend} 
            disabled={loading}
            className="send-btn"
          >
            {loading ? '...' : '→'}
          </button>
        </div>
      </div>
    </div>
  );
}