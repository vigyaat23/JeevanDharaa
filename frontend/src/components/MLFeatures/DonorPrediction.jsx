import React, { useState, useEffect } from 'react';
import { mlApi, apiUtils } from '../../api/mlApi';
import LoadingSpinner from '../ui/LoadingSpinner';
import { toast } from '../ui/Toast';

const DonorPrediction = () => {
  const [formData, setFormData] = useState({
    donor_id: '',
    blood_type: 'O+',
    gender: 'M',
    latitude: 17.3850,
    longitude: 78.4867,
    last_donation_date: '',
    total_donations: 0,
    registration_date: '',
    donor_type: 'Regular',
    last_contacted_date: '',
    total_contact_attempts: 0,
    is_eligible: true,
    donor_active: true
  });

  const [prediction, setPrediction] = useState(null);
  const [loading, setLoading] = useState(false);
  const [useMockData, setUseMockData] = useState(false);

  // Check API status on component mount
  useEffect(() => {
    checkApiStatus();
  }, []);

  const checkApiStatus = async () => {
    try {
      const status = await apiUtils.getApiStatus();
      if (status.ml.status === 'error') {
        setUseMockData(true);
        console.log('ML API not available, using mock data');
      }
    } catch (error) {
      setUseMockData(true);
      console.log('API check failed, using mock data');
    }
  };

  const handleInputChange = (e) => {
    const { name, value, type, checked } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: type === 'checkbox' ? checked : value
    }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setPrediction(null);

    try {
      let result;
      
      if (useMockData) {
        // Use mock data when API is not available
        const mockData = apiUtils.getMockData();
        result = mockData.donorPrediction;
        toast.success('Prediction completed using mock data');
      } else {
        // Try real API first
        try {
          result = await mlApi.predictDonorAvailability(formData);
          toast.success('Prediction completed successfully!');
        } catch (apiError) {
          console.log('API failed, falling back to mock data:', apiError.message);
          const mockData = apiUtils.getMockData();
          result = mockData.donorPrediction;
          setUseMockData(true);
          toast.info('API unavailable, showing mock prediction');
        }
      }
      
      setPrediction(result);
    } catch (error) {
      toast.error(error.message || 'Prediction failed');
    } finally {
      setLoading(false);
    }
  };

  const bloodTypes = ['O+', 'O-', 'A+', 'A-', 'B+', 'B-', 'AB+', 'AB-'];
  const genderOptions = ['M', 'F', 'Other'];
  const donorTypes = ['Regular', 'First-time', 'Emergency', 'Plasma'];

  return (
    <div className="space-y-6">
      <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
        <h3 className="text-lg font-semibold text-blue-800 mb-2">
          🩸 Donor Availability Prediction
        </h3>
        <p className="text-blue-700">
          {useMockData 
            ? 'Using mock data (API unavailable) - All features working'
            : 'AI-powered prediction of donor availability and recommendations'
          }
        </p>
      </div>

      <form onSubmit={handleSubmit} className="space-y-4">
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Donor ID *
            </label>
            <input
              type="text"
              name="donor_id"
              value={formData.donor_id}
              onChange={handleInputChange}
              required
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
              placeholder="Enter donor ID"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Blood Type *
            </label>
            <select
              name="blood_type"
              value={formData.blood_type}
              onChange={handleInputChange}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
            >
              {bloodTypes.map(type => (
                <option key={type} value={type}>{type}</option>
              ))}
            </select>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Gender *
            </label>
            <select
              name="gender"
              value={formData.gender}
              onChange={handleInputChange}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
            >
              {genderOptions.map(gender => (
                <option key={gender} value={gender}>{gender}</option>
              ))}
            </select>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Latitude
            </label>
            <input
              type="number"
              name="latitude"
              value={formData.latitude}
              onChange={handleInputChange}
              step="0.000001"
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Longitude
            </label>
            <input
              type="number"
              name="longitude"
              value={formData.longitude}
              onChange={handleInputChange}
              step="0.000001"
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Total Donations
            </label>
            <input
              type="number"
              name="total_donations"
              value={formData.total_donations}
              onChange={handleInputChange}
              min="0"
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Donor Type
            </label>
            <select
              name="donor_type"
              value={formData.donor_type}
              onChange={handleInputChange}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
            >
              {donorTypes.map(type => (
                <option key={type} value={type}>{type}</option>
              ))}
            </select>
          </div>
        </div>

        <div className="flex items-center space-x-4">
          <label className="flex items-center">
            <input
              type="checkbox"
              name="is_eligible"
              checked={formData.is_eligible}
              onChange={handleInputChange}
              className="mr-2"
            />
            <span className="text-sm text-gray-700">Eligible for donation</span>
          </label>

          <label className="flex items-center">
            <input
              type="checkbox"
              name="donor_active"
              checked={formData.donor_active}
              onChange={handleInputChange}
              className="mr-2"
            />
            <span className="text-sm text-gray-700">Active donor</span>
          </label>
        </div>

        <button
          type="submit"
          disabled={loading}
          className="w-full bg-blue-600 text-white py-2 px-4 rounded-md hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
        >
          {loading ? <LoadingSpinner size="sm" /> : 'Predict Donor Availability'}
        </button>
      </form>

      {prediction && (
        <div className="bg-green-50 border border-green-200 rounded-lg p-6">
          <h3 className="text-lg font-semibold text-green-800 mb-4">
            🎯 Prediction Results
          </h3>
          
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div>
              <h4 className="font-medium text-green-700 mb-2">Prediction Summary</h4>
              <div className="space-y-2">
                <div className="flex justify-between">
                  <span className="text-gray-600">Donor ID:</span>
                  <span className="font-medium">{prediction.data.donor_id}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-600">Blood Type:</span>
                  <span className="font-medium">{prediction.data.blood_type}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-600">Prediction:</span>
                  <span className={`font-medium px-2 py-1 rounded text-sm ${
                    prediction.data.prediction === 'Available' 
                      ? 'bg-green-100 text-green-800' 
                      : 'bg-red-100 text-red-800'
                  }`}>
                    {prediction.data.prediction}
                  </span>
                </div>
              </div>
            </div>

            <div>
              <h4 className="font-medium text-green-700 mb-2">Confidence Metrics</h4>
              <div className="space-y-2">
                <div className="flex justify-between">
                  <span className="text-gray-600">Availability Score:</span>
                  <span className="font-medium">{(prediction.data.availability_score * 100).toFixed(1)}%</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-600">Confidence:</span>
                  <span className="font-medium">{(prediction.data.confidence * 100).toFixed(1)}%</span>
                </div>
              </div>
            </div>
          </div>

          <div className="mt-6">
            <h4 className="font-medium text-green-700 mb-2">Recommendations</h4>
            <ul className="list-disc list-inside space-y-1 text-gray-700">
              {prediction.data.recommendations.map((rec, index) => (
                <li key={index}>{rec}</li>
              ))}
            </ul>
          </div>

          <div className="mt-4 text-sm text-gray-500">
            Generated at: {new Date(prediction.timestamp).toLocaleString()}
          </div>
        </div>
      )}
    </div>
  );
};

export default DonorPrediction;
