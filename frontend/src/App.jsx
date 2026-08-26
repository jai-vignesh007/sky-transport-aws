import React, { useState } from 'react';
import './App.css';
import Wizard from './components/Wizard';
import Recommendations from './components/Recommendations';
import ChatBot from './components/ChatBot';

function App() {
  const [step, setStep] = useState('wizard'); // 'wizard' or 'results'
  const [loading, setLoading] = useState(false);
  const [profile, setProfile] = useState(null);
  const [recommendations, setRecommendations] = useState(null);
  const [error, setError] = useState(null);
  const [chatOpen, setChatOpen] = useState(false);

  const handleWizardSubmit = async (formData) => {
    setLoading(true);
    setError(null);

    try {
      // Call recommender Lambda function
      const response = await fetch(
        process.env.REACT_APP_RECOMMENDER_URL || 'https://api.example.com/recommend',
        {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
          },
          body: JSON.stringify(formData),
        }
      );

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();

      if (!data.success) {
        throw new Error(data.error || 'Failed to get recommendations');
      }

      setProfile(formData);
      setRecommendations(data.recommendations);
      setStep('results');
    } catch (err) {
      setError(err.message || 'Failed to get recommendations. Please try again.');
      console.error('Error:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleStartOver = () => {
    setStep('wizard');
    setProfile(null);
    setRecommendations(null);
    setError(null);
  };

  return (
    <div className="app">
      <header className="app-header">
        <h1>Sky Transport Service Recommender</h1>
        <p>Get your personalized compliance roadmap</p>
      </header>

      <main className="app-main">
        {error && (
          <div className="error-banner">
            <p>{error}</p>
            <button onClick={() => setError(null)}>Dismiss</button>
          </div>
        )}

        {step === 'wizard' && (
          <Wizard onSubmit={handleWizardSubmit} loading={loading} />
        )}

        {step === 'results' && profile && recommendations && (
          <div className="results-container">
            <div className="results-header">
              <h2>Your Compliance Roadmap</h2>
              <button onClick={handleStartOver} className="start-over-btn">
                Start Over
              </button>
            </div>

            <div className="results-content">
              <Recommendations
                profile={profile}
                recommendations={recommendations}
              />
            </div>
          </div>
        )}

        {loading && (
          <div className="loading">
            <p>Analyzing your requirements...</p>
          </div>
        )}
      </main>

      {/* Floating Chat Button */}
      {step === 'results' && profile && recommendations && (
        <>
          {/* Chat Icon Button */}
          <button
            className="floating-chat-button"
            onClick={() => setChatOpen(!chatOpen)}
            title="Ask our compliance expert"
          >
            💬
          </button>

          {/* Chat Side Panel */}
          <div className={`chat-side-panel ${chatOpen ? 'open' : ''}`}>
            <div className="chat-panel-header">
              <h3>Compliance Expert</h3>
              <button
                className="chat-close-btn"
                onClick={() => setChatOpen(false)}
              >
                ✕
              </button>
            </div>
            <ChatBot profile={profile} recommendations={recommendations} />
          </div>

          {/* Chat Panel Overlay (click to close) */}
          {chatOpen && (
            <div
              className="chat-panel-overlay"
              onClick={() => setChatOpen(false)}
            />
          )}
        </>
      )}

      <footer className="app-footer">
        <p>
          &copy; 2024 Sky Transport Solutions. All rights reserved.
        </p>
      </footer>
    </div>
  );
}

export default App;