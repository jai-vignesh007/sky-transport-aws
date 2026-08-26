import React, { useState } from 'react';

function Recommendations({ profile, recommendations }) {
  const [expandedService, setExpandedService] = useState(null);

  const totalCost = recommendations.reduce((sum, rec) => sum + rec.cost, 0);
  const immediateActions = recommendations.filter(r => r.priority <= 5).length;

  const toggleExpanded = (serviceId) => {
    setExpandedService(expandedService === serviceId ? null : serviceId);
  };

  return (
    <div className="recommendations">
      <div className="recommendations-header">
        <h3>Your Compliance Requirements</h3>
      </div>

      <div className="profile-summary">
        <div className="summary-item">
          <span className="label">State:</span>
          <span className="value">{profile.state}</span>
        </div>
        <div className="summary-item">
          <span className="label">Fleet:</span>
          <span className="value">{profile.fleet_size} truck(s)</span>
        </div>
        <div className="summary-item">
          <span className="label">Operation:</span>
          <span className="value">{profile.operation_type}</span>
        </div>
        <div className="summary-item">
          <span className="label">GVW:</span>
          <span className="value">{profile.gvwr.toLocaleString()} lbs</span>
        </div>
        <div className="summary-item">
          <span className="label">Cargo:</span>
          <span className="value">{profile.cargo_type}</span>
        </div>
      </div>

      <div className="recommendations-stats">
        <div className="stat">
          <div className="stat-number">{recommendations.length}</div>
          <div className="stat-label">Services Needed</div>
        </div>
        <div className="stat">
          <div className="stat-number">${totalCost.toLocaleString()}</div>
          <div className="stat-label">Estimated Cost</div>
        </div>
        <div className="stat">
          <div className="stat-number">{immediateActions}</div>
          <div className="stat-label">Immediate Actions</div>
        </div>
      </div>

      <div className="services-list">
        <h4>Services (in priority order)</h4>
        {recommendations.map((service, index) => (
          <div
            key={service.service_id}
            className={`service-card ${expandedService === service.service_id ? 'expanded' : ''}`}
          >
            <div
              className="service-header"
              onClick={() => toggleExpanded(service.service_id)}
            >
              <div className="service-priority">
                <span className="priority-number">{service.priority}</span>
              </div>

              <div className="service-info">
                <h5>{service.name}</h5>
                <p className="category">{service.category}</p>
              </div>

              <div className="service-meta">
                <div className="deadline">
                  <span className="label">Deadline:</span>
                  <span className="value">{service.deadline}</span>
                </div>
                <div className="cost">
                  <span className="label">Cost:</span>
                  <span className="value">${service.cost}</span>
                </div>
              </div>

              <div className="expand-icon">
                {expandedService === service.service_id ? '▼' : '▶'}
              </div>
            </div>

            {expandedService === service.service_id && (
              <div className="service-details">
                <p className="description">{service.description}</p>
                {service.reason && (
                  <div className="reason">
                    <strong>Why you need this:</strong>
                    <p>{service.reason}</p>
                  </div>
                )}
              </div>
            )}
          </div>
        ))}
      </div>

      <div className="recommendations-footer">
        <p>
          Click on any service to see more details. You can implement these in priority order or discuss with our support team.
        </p>
      </div>
    </div>
  );
}

export default Recommendations;