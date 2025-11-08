import React from 'react';

function DataTable({ data }) {
  if (!data || data.length === 0) {
    return null;
  }

  return (
    <div className="card">
      <h2>Equipment Data Table</h2>
      <div style={{ overflowX: 'auto' }}>
        <table>
          <thead>
            <tr>
              <th>Equipment Name</th>
              <th>Type</th>
              <th>Flowrate (L/min)</th>
              <th>Pressure (bar)</th>
              <th>Temperature (°C)</th>
            </tr>
          </thead>
          <tbody>
            {data.map((row, index) => (
              <tr key={index}>
                <td>{row['Equipment Name']}</td>
                <td>{row.Type}</td>
                <td>{row.Flowrate}</td>
                <td>{row.Pressure}</td>
                <td>{row.Temperature}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}

export default DataTable;

