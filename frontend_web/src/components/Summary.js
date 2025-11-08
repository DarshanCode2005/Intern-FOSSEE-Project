import React from 'react';

function Summary({ data }) {
  if (!data || !data.summary) {
    return null;
  }

  const { summary } = data;

  return (
    <div className="card">
      <h2>Summary Statistics</h2>
      <div className="summary-grid">
        <div className="summary-item">
          <h4>Total Equipment</h4>
          <p>{summary.total_count}</p>
        </div>
        <div className="summary-item">
          <h4>Avg Flowrate</h4>
          <p>{summary.avg_flowrate} L/min</p>
        </div>
        <div className="summary-item">
          <h4>Avg Pressure</h4>
          <p>{summary.avg_pressure} bar</p>
        </div>
        <div className="summary-item">
          <h4>Avg Temperature</h4>
          <p>{summary.avg_temperature} °C</p>
        </div>
      </div>
      
      {summary.type_distribution && (
        <div style={{ marginTop: '2rem', paddingTop: '1.5rem', borderTop: '2px solid #e2e8f0' }}>
          <h3>Equipment Type Distribution</h3>
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: '1rem', marginTop: '1.25rem' }}>
            {Object.entries(summary.type_distribution).map(([type, count], index) => {
              const colors = [
                'linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%)',
                'linear-gradient(135deg, #8b5cf6 0%, #a855f7 100%)',
                'linear-gradient(135deg, #a855f7 0%, #9333ea 100%)',
                'linear-gradient(135deg, #9333ea 0%, #7c3aed 100%)',
                'linear-gradient(135deg, #7c3aed 0%, #6366f1 100%)',
                'linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%)',
              ];
              return (
                <div
                  key={type}
                  className="type-badge"
                  style={{
                    background: colors[index % colors.length],
                    color: 'white',
                    padding: '0.875rem 1.75rem',
                    borderRadius: '12px',
                    fontWeight: '600',
                    boxShadow: '0 4px 12px rgba(0, 0, 0, 0.15)',
                    transition: 'all 0.3s ease',
                    cursor: 'default',
                  }}
                  onMouseEnter={(e) => {
                    e.currentTarget.style.transform = 'translateY(-3px) scale(1.05)';
                    e.currentTarget.style.boxShadow = '0 6px 20px rgba(0, 0, 0, 0.2)';
                  }}
                  onMouseLeave={(e) => {
                    e.currentTarget.style.transform = 'translateY(0) scale(1)';
                    e.currentTarget.style.boxShadow = '0 4px 12px rgba(0, 0, 0, 0.15)';
                  }}
                >
                  <strong>{type}:</strong> {count}
                </div>
              );
            })}
          </div>
        </div>
      )}
    </div>
  );
}

export default Summary;

