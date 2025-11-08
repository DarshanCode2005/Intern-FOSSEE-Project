import React, { useState, useEffect } from 'react';
import './App.css';
import { AuthProvider, useAuth } from './contexts/AuthContext';
import FileUpload from './components/FileUpload';
import DataTable from './components/DataTable';
import Charts from './components/Charts';
import History from './components/History';
import Summary from './components/Summary';
import Login from './components/Login';
import Register from './components/Register';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000/api';
function AppContent() {
  const [currentData, setCurrentData] = useState(null);
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(false);
  const [showRegister, setShowRegister] = useState(false);
  const { isAuthenticated, getAuthHeaders, refreshAccessToken, logout: authLogout, user } = useAuth();

  const fetchHistory = async () => {
    if (!isAuthenticated) {
      return;
    }
    
    try {
      let headers = getAuthHeaders();
      let response = await fetch(`${API_BASE_URL}/history/`, {
        headers: headers,
      });

      // If token expired, try to refresh
      if (response.status === 401) {
        const newToken = await refreshAccessToken();
        if (newToken) {
          headers = getAuthHeaders();
          response = await fetch(`${API_BASE_URL}/history/`, {
            headers: headers,
          });
        } else {
          return;
        }
      }

      if (response.ok) {
        const data = await response.json();
        setHistory(data);
      }
    } catch (error) {
      console.error('Error fetching history:', error);
    }
  };

  // Clear all data when authentication state changes (logout or new login)
  useEffect(() => {
    if (!isAuthenticated) {
      // User logged out - clear all data immediately
      setCurrentData(null);
      setHistory([]);
    } else {
      // User logged in - clear old data first, then fetch fresh data
      setCurrentData(null);
      setHistory([]);
      // Small delay to ensure state is cleared before fetching
      setTimeout(() => {
        fetchHistory();
      }, 100);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [isAuthenticated]);

  // Handle logout with data clearing
  const handleLogout = async () => {
    // Clear local state first
    setCurrentData(null);
    setHistory([]);
    // Then call auth logout
    await authLogout();
  };

  const handleUploadSuccess = (data) => {
    setCurrentData(data);
    fetchHistory(); // Refresh history
  };

  const handleDatasetSelect = async (datasetId) => {
    try {
      setLoading(true);
      let headers = getAuthHeaders();
      let response = await fetch(`${API_BASE_URL}/dataset/${datasetId}/`, {
        headers: headers,
      });

      // If token expired, try to refresh
      if (response.status === 401) {
        const newToken = await refreshAccessToken();
        if (newToken) {
          headers = getAuthHeaders();
          response = await fetch(`${API_BASE_URL}/dataset/${datasetId}/`, {
            headers: headers,
          });
        } else {
          throw new Error('Authentication required');
        }
      }
      
      if (!response.ok) {
        throw new Error(`Failed to fetch dataset: ${response.statusText}`);
      }
      
      const data = await response.json();
      
      // Validate that the response has the expected structure
      if (data.error) {
        throw new Error(data.error);
      }
      
      if (!data.data || !data.summary) {
        throw new Error('Invalid dataset format received from server');
      }
      
      setCurrentData(data);
      
      // Scroll to top to show the loaded data
      window.scrollTo({ top: 0, behavior: 'smooth' });
    } catch (error) {
      console.error('Error fetching dataset:', error);
      alert(`Error loading dataset: ${error.message}. Please try again.`);
    } finally {
      setLoading(false);
    }
  };

  const handleGenerateReport = async (datasetId) => {
    try {
      setLoading(true);
      let headers = getAuthHeaders();
      
      // Fetch PDF as blob with authentication
      let response = await fetch(`${API_BASE_URL}/report/${datasetId}/`, {
        headers: headers,
      });

      // If token expired, try to refresh
      if (response.status === 401) {
        const newToken = await refreshAccessToken();
        if (newToken) {
          headers = getAuthHeaders();
          response = await fetch(`${API_BASE_URL}/report/${datasetId}/`, {
            headers: headers,
          });
        } else {
          alert('Session expired. Please login again.');
          return;
        }
      }

      if (!response.ok) {
        throw new Error(`Failed to generate PDF: ${response.statusText}`);
      }

      // Get PDF as blob
      const blob = await response.blob();
      
      // Create blob URL and open in new tab
      const blobUrl = window.URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = blobUrl;
      link.download = `equipment_report_${datasetId}.pdf`;
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
      
      // Clean up blob URL after a delay
      setTimeout(() => {
        window.URL.revokeObjectURL(blobUrl);
      }, 100);
    } catch (error) {
      console.error('Error generating PDF report:', error);
      alert(`Error generating PDF report: ${error.message}. Please try again.`);
    } finally {
      setLoading(false);
    }
  };

  // Show login/register if not authenticated
  if (!isAuthenticated) {
    return (
      <div className="App">
        <header className="App-header">
          <h1>Chemical Equipment Parameter Visualizer</h1>
          <p>Upload CSV files to analyze and visualize chemical equipment data</p>
        </header>
        {showRegister ? (
          <Register onSwitchToLogin={() => setShowRegister(false)} />
        ) : (
          <Login onSwitchToRegister={() => setShowRegister(true)} />
        )}
      </div>
    );
  }

  return (
    <div className="App">
      <header className="App-header">
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', width: '100%', maxWidth: '1400px', margin: '0 auto' }}>
          <div>
            <h1>Chemical Equipment Parameter Visualizer</h1>
            <p>Upload CSV files to analyze and visualize chemical equipment data</p>
          </div>
          <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
            <span style={{ color: 'rgba(255, 255, 255, 0.9)' }}>Welcome, {user?.username}</span>
            <button onClick={handleLogout} className="button" style={{ margin: 0, padding: '0.5rem 1rem', fontSize: '0.9rem' }}>
              Logout
            </button>
          </div>
        </div>
      </header>

      <main className="App-main">
        <div className="container">
          <FileUpload 
            onUploadSuccess={handleUploadSuccess}
            loading={loading}
            setLoading={setLoading}
          />

          {currentData && (
            <>
              <Summary data={currentData} />
              <DataTable data={currentData.data} />
              <Charts data={currentData} />
            </>
          )}

          <History 
            history={history}
            onDatasetSelect={handleDatasetSelect}
            onGenerateReport={handleGenerateReport}
          />
        </div>
      </main>
    </div>
  );
}

function App() {
  return (
    <AuthProvider>
      <AppContent />
    </AuthProvider>
  );
}

export default App;

