#!/usr/bin/env node

/**
 * Frontend-Backend Integration Test Script
 * 
 * This script tests the connection between frontend and backend APIs
 * Run this after starting both servers to verify connectivity
 */

const axios = require('axios');

// Configuration
const ML_API_URL = 'http://localhost:8000';
const BACKEND_API_URL = 'http://localhost:8001';
const FRONTEND_URL = 'http://localhost:5173';

// Test functions
async function testMLAPI() {
  console.log('🧪 Testing ML API (Port 8000)...');
  
  try {
    // Test health endpoint
    const healthResponse = await axios.get(`${ML_API_URL}/health`);
    console.log('✅ ML API Health Check:', healthResponse.data);
    
    // Test donor prediction endpoint
    const testDonorData = {
      donor_id: "test_user_123",
      blood_type: "A+",
      gender: "Male",
      latitude: 17.3922792,
      longitude: 78.4602749,
      total_donations: 5,
      last_donation_date: "2024-01-15"
    };
    
    const predictionResponse = await axios.post(
      `${ML_API_URL}/predict/donor-availability`,
      testDonorData
    );
    console.log('✅ ML API Donor Prediction:', predictionResponse.data);
    
    return true;
  } catch (error) {
    console.error('❌ ML API Test Failed:', error.message);
    if (error.response) {
      console.error('Response Status:', error.response.status);
      console.error('Response Data:', error.response.data);
    }
    return false;
  }
}

async function testBackendAPI() {
  console.log('\n🧪 Testing Backend API (Port 8001)...');
  
  try {
    // Test health endpoint
    const healthResponse = await axios.get(`${BACKEND_API_URL}/`);
    console.log('✅ Backend API Health Check:', healthResponse.data);
    
    // Test data endpoint
    const dataResponse = await axios.get(`${BACKEND_API_URL}/data`);
    console.log('✅ Backend API Data Endpoint:', `Received ${dataResponse.data.length} records`);
    
    return true;
  } catch (error) {
    console.error('❌ Backend API Test Failed:', error.message);
    if (error.response) {
      console.error('Response Status:', error.response.status);
      console.error('Response Data:', error.response.data);
    }
    return false;
  }
}

async function testFrontend() {
  console.log('\n🧪 Testing Frontend (Port 5173)...');
  
  try {
    const response = await axios.get(FRONTEND_URL);
    console.log('✅ Frontend Response Status:', response.status);
    console.log('✅ Frontend is accessible');
    return true;
  } catch (error) {
    console.error('❌ Frontend Test Failed:', error.message);
    return false;
  }
}

async function testCORS() {
  console.log('\n🧪 Testing CORS Configuration...');
  
  try {
    // Test CORS preflight for ML API
    const corsResponse = await axios.options(`${ML_API_URL}/health`);
    console.log('✅ ML API CORS Headers:', corsResponse.headers);
    
    // Test CORS preflight for Backend API
    const backendCorsResponse = await axios.options(`${BACKEND_API_URL}/`);
    console.log('✅ Backend API CORS Headers:', backendCorsResponse.headers);
    
    return true;
  } catch (error) {
    console.error('❌ CORS Test Failed:', error.message);
    return false;
  }
}

async function runAllTests() {
  console.log('🚀 Starting Frontend-Backend Integration Tests\n');
  console.log('=' .repeat(60));
  
  const results = {
    mlApi: await testMLAPI(),
    backendApi: await testBackendAPI(),
    frontend: await testFrontend(),
    cors: await testCORS()
  };
  
  console.log('\n' + '=' .repeat(60));
  console.log('📊 Test Results Summary:');
  console.log('=' .repeat(60));
  
  Object.entries(results).forEach(([test, passed]) => {
    const status = passed ? '✅ PASS' : '❌ FAIL';
    const testName = test.replace(/([A-Z])/g, ' $1').replace(/^./, str => str.toUpperCase());
    console.log(`${status} ${testName}`);
  });
  
  const totalTests = Object.keys(results).length;
  const passedTests = Object.values(results).filter(Boolean).length;
  
  console.log('\n' + '=' .repeat(60));
  console.log(`🎯 Overall Result: ${passedTests}/${totalTests} tests passed`);
  
  if (passedTests === totalTests) {
    console.log('🎉 All tests passed! Frontend-Backend integration is working correctly.');
  } else {
    console.log('⚠️ Some tests failed. Check the error messages above.');
    console.log('\n🔧 Troubleshooting Tips:');
    console.log('1. Ensure ML API server is running on port 8000');
    console.log('2. Ensure Backend API server is running on port 8001');
    console.log('3. Ensure Frontend is running on port 5173');
    console.log('4. Check CORS configuration in both APIs');
    console.log('5. Verify all required dependencies are installed');
  }
  
  console.log('\n' + '=' .repeat(60));
}

// Run tests if this script is executed directly
if (require.main === module) {
  runAllTests().catch(console.error);
}

module.exports = {
  testMLAPI,
  testBackendAPI,
  testFrontend,
  testCORS,
  runAllTests
};
