import React, { useState } from 'react';

function Wizard({ onSubmit, loading }) {
  const [step, setStep] = useState(1);
  const [formData, setFormData] = useState({
    state: 'CA',
    fleet_size: 1,
    operation_type: 'intrastate',
    gvwr: 33000,
    cargo_type: 'general',
  });

  const handleChange = (field, value) => {
    setFormData(prev => ({
      ...prev,
      [field]: value
    }));
  };

  const handleNext = () => {
    if (step < 5) {
      setStep(step + 1);
    } else {
      onSubmit(formData);
    }
  };

  const handlePrev = () => {
    if (step > 1) {
      setStep(step - 1);
    }
  };

  const states = [
    'CA', 'TX', 'FL', 'NY', 'PA', 'IL', 'OH', 'GA', 'NC', 'MI',
    'NJ', 'VA', 'WA', 'AZ', 'MA', 'TN', 'IN', 'MO', 'MD', 'CO'
  ];

  return (
    <div className="wizard">
      <div className="wizard-progress">
        <div className="progress-bar">
          <div
            className="progress-fill"
            style={{ width: `${(step / 5) * 100}%` }}
          ></div>
        </div>
        <p>Question {step} of 5</p>
      </div>

      <div className="wizard-content">
        {/* Question 1: State */}
        {step === 1 && (
          <div className="question">
            <h2>What state do you primarily operate in?</h2>
            <select
              value={formData.state}
              onChange={(e) => handleChange('state', e.target.value)}
              className="form-select"
            >
              <option value="">Select a state...</option>
              {states.map(state => (
                <option key={state} value={state}>{state}</option>
              ))}
            </select>
          </div>
        )}

        {/* Question 2: Fleet Size */}
        {step === 2 && (
          <div className="question">
            <h2>How many trucks do you have?</h2>
            <input
              type="number"
              min="1"
              max="1000"
              value={formData.fleet_size}
              onChange={(e) => handleChange('fleet_size', parseInt(e.target.value) || 1)}
              className="form-input"
            />
            <p className="hint">Enter the total number of commercial vehicles</p>
          </div>
        )}

        {/* Question 3: Operation Type */}
        {step === 3 && (
          <div className="question">
            <h2>Do you operate across state lines?</h2>
            <div className="radio-group">
              <label>
                <input
                  type="radio"
                  value="intrastate"
                  checked={formData.operation_type === 'intrastate'}
                  onChange={(e) => handleChange('operation_type', e.target.value)}
                />
                <span>No, intrastate only (within one state)</span>
              </label>
              <label>
                <input
                  type="radio"
                  value="interstate"
                  checked={formData.operation_type === 'interstate'}
                  onChange={(e) => handleChange('operation_type', e.target.value)}
                />
                <span>Yes, interstate (multiple states)</span>
              </label>
            </div>
          </div>
        )}

        {/* Question 4: GVWR */}
        {step === 4 && (
          <div className="question">
            <h2>What is your vehicle's Gross Vehicle Weight Rating (GVWR)?</h2>
            <input
              type="number"
              min="10000"
              max="150000"
              step="1000"
              value={formData.gvwr}
              onChange={(e) => handleChange('gvwr', parseInt(e.target.value) || 33000)}
              className="form-input"
            />
            <p className="hint">In pounds (lbs). Look on your vehicle's door frame.</p>
          </div>
        )}

        {/* Question 5: Cargo Type */}
        {step === 5 && (
          <div className="question">
            <h2>What type of cargo do you haul?</h2>
            <div className="radio-group">
              <label>
                <input
                  type="radio"
                  value="general"
                  checked={formData.cargo_type === 'general'}
                  onChange={(e) => handleChange('cargo_type', e.target.value)}
                />
                <span>General goods (most common)</span>
              </label>
              <label>
                <input
                  type="radio"
                  value="refrigerated"
                  checked={formData.cargo_type === 'refrigerated'}
                  onChange={(e) => handleChange('cargo_type', e.target.value)}
                />
                <span>Refrigerated/perishable</span>
              </label>
              <label>
                <input
                  type="radio"
                  value="hazmat"
                  checked={formData.cargo_type === 'hazmat'}
                  onChange={(e) => handleChange('cargo_type', e.target.value)}
                />
                <span>Hazardous materials</span>
              </label>
            </div>
          </div>
        )}
      </div>

      <div className="wizard-actions">
        <button
          onClick={handlePrev}
          disabled={step === 1}
          className="btn btn-secondary"
        >
          Previous
        </button>

        <button
          onClick={handleNext}
          disabled={loading}
          className="btn btn-primary"
        >
          {loading ? 'Loading...' : step === 5 ? 'Get Recommendations' : 'Next'}
        </button>
      </div>
    </div>
  );
}

export default Wizard;