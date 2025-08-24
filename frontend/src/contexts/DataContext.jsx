import React, { createContext, useContext, useState, useEffect } from 'react';
import { backendApi } from '../api/mlApi';

const DataContext = createContext();

export const useData = () => {
  const context = useContext(DataContext);
  if (!context) {
    throw new Error('useData must be used within a DataProvider');
  }
  return context;
};

export const DataProvider = ({ children }) => {
  const [data, setData] = useState([]);
  const [analysis, setAnalysis] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  // Check if we have data
  const hasData = data.length > 0;

  const loadData = async () => {
    setLoading(true);
    setError(null);
    try {
      const result = await backendApi.getDataset();
      if (result.success) {
        setData(result.data);
        console.log('Data loaded successfully:', result.data);
      } else {
        throw new Error(result.message || 'Failed to load data');
      }
    } catch (error) {
      console.error('Error loading data:', error);
      setError(error.message);
      // Don't fall back to sample data - let the user know the backend is needed
      setData([]);
    } finally {
      setLoading(false);
    }
  };

  const runDataAnalysis = async () => {
    setLoading(true);
    setError(null);
    try {
      const result = await backendApi.runAnalysis();
      if (result.success) {
        setAnalysis(result.data);
        console.log('Analysis completed successfully:', result.data);
      } else {
        throw new Error(result.message || 'Analysis failed');
      }
    } catch (error) {
      console.error('Error running analysis:', error);
      setError(error.message);
      // Don't fall back to sample analysis - let the user know the backend is needed
      setAnalysis(null);
    } finally {
      setLoading(false);
    }
  };

  const clearData = () => {
    setData([]);
    setAnalysis(null);
    setError(null);
  };

  const value = {
    data,
    analysis,
    loading,
    error,
    hasData,
    loadData,
    runDataAnalysis,
    clearData
  };

  return (
    <DataContext.Provider value={value}>
      {children}
    </DataContext.Provider>
  );
};
