import React, { useState } from 'react';
import { useAuth } from '../contexts/AuthContext';
import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000/api';

function FileUpload({ onUploadSuccess, loading, setLoading }) {
  const [file, setFile] = useState(null);
  const [error, setError] = useState(null);
  const [success, setSuccess] = useState(null);
  const { getAuthHeaders, refreshAccessToken, isAuthenticated } = useAuth();

  // Clear file selection when authentication changes
  React.useEffect(() => {
    if (!isAuthenticated) {
      setFile(null);
      setError(null);
      setSuccess(null);
      const fileInput = document.getElementById('file-input');
      if (fileInput) {
        fileInput.value = '';
      }
    }
  }, [isAuthenticated]);

  const handleFileChange = (e) => {
    const selectedFile = e.target.files[0];
    if (selectedFile) {
      if (selectedFile.name.endsWith('.csv')) {
        setFile(selectedFile);
        setError(null);
        setSuccess(null);
      } else {
        setError('Please select a CSV file');
        setFile(null);
      }
    }
  };

  const handleUpload = async () => {
    if (!file) {
      setError('Please select a file first');
      return;
    }

    setLoading(true);
    setError(null);
    setSuccess(null);

    const formData = new FormData();
    formData.append('file', file);

    try {
      let headers = getAuthHeaders();
      // Remove Content-Type for FormData, browser will set it with boundary
      delete headers['Content-Type'];
      
      let response = await axios.post(`${API_BASE_URL}/upload/`, formData, {
        headers: headers,
      });

      // If token expired, try to refresh
      if (response.status === 401) {
        const newToken = await refreshAccessToken();
        if (newToken) {
          headers = getAuthHeaders();
          delete headers['Content-Type'];
          response = await axios.post(`${API_BASE_URL}/upload/`, formData, {
            headers: headers,
          });
        } else {
          throw new Error('Authentication required');
        }
      }

      setSuccess(`File "${file.name}" uploaded successfully!`);
      setFile(null);
      document.getElementById('file-input').value = '';
      onUploadSuccess(response.data);
    } catch (err) {
      setError(err.response?.data?.error || err.message || 'Failed to upload file. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="card">
      <h2>Upload CSV File</h2>
      <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '1rem', flexWrap: 'wrap' }}>
          <input
            type="file"
            id="file-input"
            accept=".csv"
            onChange={handleFileChange}
            className="input-file"
          />
          <label htmlFor="file-input" className="file-input-label">
            Choose CSV File
          </label>
          {file && (
            <div style={{
              display: 'flex',
              alignItems: 'center',
              gap: '0.5rem',
              padding: '0.75rem 1.25rem',
              background: 'linear-gradient(135deg, #f7fafc 0%, #edf2f7 100%)',
              borderRadius: '10px',
              border: '2px solid #e2e8f0',
              fontWeight: '500',
              color: '#2d3748',
            }}>
              <span style={{ fontSize: '1.2rem' }}>📄</span>
              <span>{file.name}</span>
              <span style={{ fontSize: '0.875rem', color: '#718096' }}>
                ({(file.size / 1024).toFixed(2)} KB)
              </span>
            </div>
          )}
        </div>
        {file && (
          <button onClick={handleUpload} className="button" disabled={loading}>
            {loading ? (
              <span style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                <span className="spinner"></span>
                Uploading...
              </span>
            ) : (
              '📤 Upload File'
            )}
          </button>
        )}
      </div>
      {error && <div className="error">{error}</div>}
      {success && <div className="success">{success}</div>}
    </div>
  );
}

export default FileUpload;

