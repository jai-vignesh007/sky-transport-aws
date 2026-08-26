import React, { useState, useEffect, useRef } from 'react';
import ReactMarkdown from 'react-markdown';

export default function ChatBot({ recommendations, profile }) {
  const [messages, setMessages] = useState([
    { role: 'assistant', content: "Hi! I'm your compliance expert. Ask me anything." }
  ]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const containerRef = useRef(null);

  useEffect(() => {
    if (containerRef.current) {
      containerRef.current.scrollTop = containerRef.current.scrollHeight;
    }
  }, [messages]);

  const handleSend = async () => {
    if (!input.trim()) return;
    
    const userMessage = input;
    setInput('');
    setMessages(prev => [...prev, { role: 'user', content: userMessage }]);
    setLoading(true);

    try {
      const response = await fetch(process.env.REACT_APP_BOT_URL || '/api/bot', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          question: userMessage,
          profile: profile || {},
          recommendations: recommendations || []
        })
      });
      
      const data = await response.json();
      if (data.success) {
        setMessages(prev => [...prev, { role: 'assistant', content: data.answer }]);
      } else {
        setMessages(prev => [...prev, { role: 'assistant', content: `Error: ${data.error}` }]);
      }
    } catch (error) {
      setMessages(prev => [...prev, { role: 'assistant', content: `Error: ${error.message}` }]);
    } finally {
      setLoading(false);
    }
  };

  const panelStyle = {
    position: 'fixed',
    right: '20px',
    bottom: '20px',
    width: '400px',
    height: '600px',
    background: 'white',
    borderRadius: '12px',
    boxShadow: '0 5px 40px rgba(0, 0, 0, 0.16)',
    display: 'flex',
    flexDirection: 'column',
    zIndex: 9999,
    overflow: 'hidden',
    fontFamily: '-apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif'
  };

  const headerStyle = {
    padding: '16px',
    background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
    color: 'white',
    fontWeight: '600',
    fontSize: '16px',
    flexShrink: 0
  };

  const bodyStyle = {
    flex: 1,
    overflowY: 'auto',
    overflowX: 'hidden',
    padding: '16px',
    display: 'flex',
    flexDirection: 'column',
    gap: '12px',
    background: '#f9fafb',
    minHeight: 0
  };

  const messageStyle = (role) => ({
    padding: '12px 14px',
    borderRadius: '8px',
    wordWrap: 'break-word',
    overflowWrap: 'break-word',
    lineHeight: '1.5',
    fontSize: '14px',
    maxWidth: '85%',
    background: role === 'assistant' ? 'white' : '#667eea',
    color: role === 'assistant' ? '#333' : 'white',
    border: role === 'assistant' ? '1px solid #e5e7eb' : 'none',
    alignSelf: role === 'assistant' ? 'flex-start' : 'flex-end'
  });

  const footerStyle = {
    display: 'flex',
    gap: '8px',
    padding: '12px 16px',
    borderTop: '1px solid #e5e7eb',
    background: 'white',
    flexShrink: 0,
    height: '56px',
    alignItems: 'center'
  };

  const inputStyle = {
    flex: 1,
    border: '1px solid #d1d5db',
    borderRadius: '6px',
    padding: '10px 12px',
    fontSize: '14px',
    fontFamily: 'inherit',
    outline: 'none',
    transition: 'border-color 0.2s'
  };

  const buttonStyle = {
    padding: '10px 16px',
    background: loading ? '#d1d5db' : '#667eea',
    color: 'white',
    border: 'none',
    borderRadius: '6px',
    cursor: loading ? 'not-allowed' : 'pointer',
    fontWeight: '600',
    fontSize: '14px',
    flexShrink: 0,
    height: '40px',
    transition: 'background 0.2s'
  };

  const markdownStyle = {
    margin: 0,
    padding: 0
  };

  return (
    <div style={panelStyle}>
      <div style={headerStyle}>Compliance Expert</div>
      
      <div style={bodyStyle} ref={containerRef}>
        {messages.map((msg, i) => (
          <div key={i} style={messageStyle(msg.role)}>
            <div style={markdownStyle}>
              <ReactMarkdown
                components={{
                  p: ({node, ...props}) => <p style={{margin: 0, ...props.style}} {...props} />,
                  ul: ({node, ...props}) => <ul style={{margin: '8px 0', paddingLeft: '20px', ...props.style}} {...props} />,
                  ol: ({node, ...props}) => <ol style={{margin: '8px 0', paddingLeft: '20px', ...props.style}} {...props} />,
                  li: ({node, ...props}) => <li style={{margin: '4px 0', ...props.style}} {...props} />,
                  strong: ({node, ...props}) => <strong style={{fontWeight: 600, ...props.style}} {...props} />,
                  a: ({node, ...props}) => <a style={{color: 'inherit', textDecoration: 'underline', ...props.style}} {...props} />
                }}
              >
                {msg.content}
              </ReactMarkdown>
            </div>
          </div>
        ))}
      </div>
      
      <div style={footerStyle}>
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyPress={(e) => {
            if (e.key === 'Enter' && !loading) handleSend();
          }}
          placeholder="Ask a question..."
          disabled={loading}
          style={inputStyle}
        />
        <button 
          onClick={handleSend} 
          disabled={loading}
          style={buttonStyle}
        >
          {loading ? '...' : 'Send'}
        </button>
      </div>
    </div>
  );
}