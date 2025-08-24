import axios from 'axios';

// API Configuration
const ML_API_BASE_URL = 'http://localhost:8000';  // ML API server
const BACKEND_API_BASE_URL = 'http://localhost:8001';  // Simple backend server

export async function fetchData() {
  try {
    console.log('Calling:', `${BACKEND_API_BASE_URL}/data`);
    const response = await axios.get(`${BACKEND_API_BASE_URL}/data`, { withCredentials: true });
    console.log('Response received:', response.status);
    return response.data;
  } catch (error) {
    console.error('fetchData error:', error);
    if (!error.response) {
      console.error('Network error - no response received');
      throw new Error('Cannot connect to server. Is the backend running?');
    } else {
      console.error('Server error:', error.response.status, error.response.data);
      throw new Error(`Server error: ${error.response.status}`);
    }
  }
}

export async function runAnalysis() {
  try {
    console.log('Calling:', `${BACKEND_API_BASE_URL}/analyze`);
    const response = await axios.post(`${BACKEND_API_BASE_URL}/analyze`, null, { withCredentials: true });
    console.log('Response received:', response.status);
    return response.data;
  } catch (error) {
    console.error('runAnalysis error:', error);
    if (!error.response) {
      console.error('Network error - no response received');
      throw new Error('Cannot connect to server. Is the backend running?');
    } else {
      console.error('Server error:', error.response.status, error.response.data);
      throw new Error(`Server error: ${error.response.status}`);
    }
  }
}

