import React from 'react';
import SHAPDashboard from './components/SHAPDashboard.jsx';
import ErrorBoundary from './components/ErrorBoundary.jsx';
import './index.css';

function App() {
  return (
    <ErrorBoundary>
      <div className="App">
        <SHAPDashboard />
      </div>
    </ErrorBoundary>
  );
}

export default App;

