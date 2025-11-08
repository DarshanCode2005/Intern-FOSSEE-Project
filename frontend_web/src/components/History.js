import React from 'react';

function History({ history, onDatasetSelect, onGenerateReport }) {
  if (!history || history.length === 0) {
    return null;
  }

  return (
    <div className="card">
      <h2>Upload History (Last 5 Datasets)</h2>
      <ul className="history-list">
        {history.map((dataset) => (
          <li key={dataset.id} className="history-item">
            <div className="history-item-info">
              <strong>{dataset.filename}</strong>
              <br />
              <small>
                Uploaded: {new Date(dataset.uploaded_at).toLocaleString()} | 
                Total Equipment: {dataset.total_count}
              </small>
            </div>
            <div className="history-item-actions">
              <button
                className="button"
                onClick={() => onDatasetSelect(dataset.id)}
                style={{ padding: '0.5rem 1rem', fontSize: '0.9rem' }}
              >
                View
              </button>
              <button
                className="button"
                onClick={() => onGenerateReport(dataset.id)}
                style={{ padding: '0.5rem 1rem', fontSize: '0.9rem' }}
              >
                PDF Report
              </button>
            </div>
          </li>
        ))}
      </ul>
    </div>
  );
}

export default History;

