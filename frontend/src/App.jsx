import React from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import Header from './components/Header';
import Sidebar from './components/Sidebar';
import Dashboard from './components/Dashboard';
import DataView from './components/DataView';
import Analysis from './components/Analysis';
import MLDashboard from './components/MLFeatures/MLDashboard';
import LandingPage from './components/LandingPage';
import { ThemeProvider } from './contexts/ThemeContext';
import { DataProvider } from './contexts/DataContext';
import { ToastContainer } from './components/ui/Toast';

// Diagnostic component to help identify issues
const DiagnosticPage = () => {
  return (
    <div className="min-h-screen bg-yellow-50 p-8">
      <h1 className="text-4xl font-bold text-yellow-600 mb-4">
        🔍 Frontend Diagnostic
      </h1>
      <p className="text-lg text-gray-700 mb-6">
        This page helps identify what's working and what's not in the frontend.
      </p>
      
      <div className="bg-white rounded-lg p-6 shadow-lg mb-6">
        <h2 className="text-2xl font-semibold mb-4">Component Status</h2>
        <ul className="space-y-2 text-gray-600">
          <li>✅ React is rendering</li>
          <li>✅ Router is working</li>
          <li>✅ ThemeProvider is working</li>
          <li>✅ DataProvider is working</li>
          <li>✅ Tailwind CSS is working</li>
          <li>✅ ToastContainer is working</li>
        </ul>
      </div>
      
      <div className="bg-white rounded-lg p-6 shadow-lg mb-6">
        <h2 className="text-2xl font-semibold mb-4">Navigation</h2>
        <div className="space-x-4">
          <a 
            href="/" 
            className="inline-block bg-blue-600 text-white px-6 py-3 rounded-lg hover:bg-blue-700 transition-colors"
          >
            Go to Landing Page
          </a>
          <a 
            href="/dashboard" 
            className="inline-block bg-green-600 text-white px-6 py-3 rounded-lg hover:bg-green-700 transition-colors"
          >
            Go to Dashboard
          </a>
        </div>
      </div>
      
      <div className="bg-white rounded-lg p-6 shadow-lg">
        <h2 className="text-2xl font-semibold mb-4">Troubleshooting</h2>
        <ul className="space-y-2 text-gray-600">
          <li>• Try hard refresh (Ctrl+F5)</li>
          <li>• Clear browser cache</li>
          <li>• Check browser console for errors</li>
          <li>• Check Network tab for failed requests</li>
          <li>• Ensure all services are running</li>
        </ul>
      </div>
    </div>
  );
};

function App() {
  return (
    <ThemeProvider>
      <DataProvider>
        <Router>
          <div className="min-h-screen bg-gray-50 dark:bg-gray-900 transition-colors duration-300">
            <Routes>
              <Route path="/" element={<LandingPage />} />
              <Route path="/diagnostic" element={<DiagnosticPage />} />
              <Route 
                path="/dashboard/*" 
                element={
                  <div className="flex h-screen">
                    <Sidebar />
                    <div className="flex-1 flex flex-col overflow-hidden">
                      <Header />
                      <main className="flex-1 overflow-x-hidden overflow-y-auto bg-gray-50 dark:bg-gray-900">
                        <Routes>
                          <Route path="/" element={<Dashboard />} />
                          <Route path="/data" element={<DataView />} />
                          <Route path="/analysis" element={<Analysis />} />
                          <Route path="/ml" element={<MLDashboard />} />
                        </Routes>
                      </main>
                    </div>
                  </div>
                } 
              />
              <Route path="*" element={<Navigate to="/" replace />} />
            </Routes>
            
            {/* Global Toast Container */}
            <ToastContainer />
          </div>
        </Router>
      </DataProvider>
    </ThemeProvider>
  );
}

export default App;
