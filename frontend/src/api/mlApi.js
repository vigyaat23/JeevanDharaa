import axios from 'axios';

// ML API Configuration
const ML_API_BASE_URL = 'http://localhost:8000';
const BACKEND_API_BASE_URL = 'http://localhost:8001';

// Create axios instances with different configurations
const mlApiClient = axios.create({
  baseURL: ML_API_BASE_URL,
  timeout: 30000, // 30 seconds for ML operations
  headers: {
    'Content-Type': 'application/json',
  },
});

const backendApiClient = axios.create({
  baseURL: BACKEND_API_BASE_URL,
  timeout: 10000, // 10 seconds for regular operations
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptors for logging
mlApiClient.interceptors.request.use(
  (config) => {
    console.log(`🚀 ML API Request: ${config.method?.toUpperCase()} ${config.url}`);
    return config;
  },
  (error) => {
    console.error('❌ ML API Request Error:', error);
    return Promise.reject(error);
  }
);

mlApiClient.interceptors.response.use(
  (response) => {
    console.log(`✅ ML API Response: ${response.status} ${response.config.url}`);
    return response;
  },
  (error) => {
    console.error('❌ ML API Response Error:', error.response?.status, error.response?.data);
    return Promise.reject(error);
  }
);

// ML API Functions
export const mlApi = {
  // Health Check
  async healthCheck() {
    try {
      const response = await mlApiClient.get('/health');
      return response.data;
    } catch (error) {
      throw new Error(`Health check failed: ${error.message}`);
    }
  },

  // Donor Availability Prediction
  async predictDonorAvailability(donorData) {
    try {
      const response = await mlApiClient.post('/predict/donor-availability', donorData);
      return response.data;
    } catch (error) {
      throw new Error(`Donor prediction failed: ${error.message}`);
    }
  },

  // Blood Demand Forecasting
  async predictBloodDemand(bloodType, region, forecastPeriods = 30, includeSeasonality = true) {
    try {
      const requestData = {
        blood_type: bloodType,
        region: region,
        forecast_periods: forecastPeriods,
        include_seasonality: includeSeasonality
      };
      const response = await mlApiClient.post('/predict/blood-demand', requestData);
      return response.data;
    } catch (error) {
      throw new Error(`Blood demand forecasting failed: ${error.message}`);
    }
  },

  // Optimal Drive Locations
  async getOptimalDriveLocations(targetRegion, maxDrives = 10, minPopulation = 1000, bloodTypePriority = null) {
    try {
      const requestData = {
        target_region: targetRegion,
        max_drives: maxDrives,
        min_population: minPopulation,
        blood_type_priority: bloodTypePriority
      };
      const response = await mlApiClient.post('/optimal-drive-locations', requestData);
      return response.data;
    } catch (error) {
      throw new Error(`Drive location optimization failed: ${error.message}`);
    }
  },

  // Donor-Recipient Matching
  async matchDonorRecipient(recipientData) {
    try {
      const response = await mlApiClient.post('/match-donor-recipient', recipientData);
      return response.data;
    } catch (error) {
      throw new Error(`Donor matching failed: ${error.message}`);
    }
  },

  // Donor Density Heatmap
  async getDonorDensityHeatmap(region = 'hyderabad', radiusKm = 5.0, bloodTypeFilter = null) {
    try {
      const params = new URLSearchParams({
        region: region,
        radius_km: radiusKm.toString()
      });
      if (bloodTypeFilter) {
        params.append('blood_type_filter', bloodTypeFilter);
      }
      const response = await mlApiClient.get(`/donor-density-heatmap?${params.toString()}`);
      return response.data;
    } catch (error) {
      throw new Error(`Heatmap generation failed: ${error.message}`);
    }
  },

  // Model Training
  async trainModel() {
    try {
      const response = await mlApiClient.post('/train-model');
      return response.data;
    } catch (error) {
      throw new Error(`Model training failed: ${error.message}`);
    }
  },

  // Batch Predictions
  async batchPredictDonors(donorsList) {
    try {
      const predictions = [];
      for (const donor of donorsList) {
        try {
          const prediction = await this.predictDonorAvailability(donor);
          predictions.push({
            donor_id: donor.donor_id,
            success: true,
            prediction: prediction
          });
        } catch (error) {
          predictions.push({
            donor_id: donor.donor_id,
            success: false,
            error: error.message
          });
        }
      }
      return predictions;
    } catch (error) {
      throw new Error(`Batch prediction failed: ${error.message}`);
    }
  }
};

// Backend API Functions (for data access)
export const backendApi = {
  // Health Check
  async healthCheck() {
    try {
      const response = await backendApiClient.get('/');
      return response.data;
    } catch (error) {
      throw new Error(`Backend health check failed: ${error.message}`);
    }
  },

  // Get Dataset
  async getDataset() {
    try {
      const response = await backendApiClient.get('/data');
      return {
        success: true,
        data: response.data,
        total_records: response.data.length,
        message: "Dataset loaded successfully from backend"
      };
    } catch (error) {
      console.error('Backend API failed:', error);
      throw new Error('Failed to load dataset from backend');
    }
  },

  // Run Analysis
  async runAnalysis() {
    try {
      const response = await backendApiClient.post('/analyze');
      return {
        success: true,
        data: response.data.data,
        message: response.data.message || "Analysis completed successfully"
      };
    } catch (error) {
      console.error('Backend API failed:', error);
      throw new Error('Failed to run analysis on backend');
    }
  }
};

// Utility Functions
export const apiUtils = {
  // Check if ML API is available
  async getApiStatus() {
    try {
      const mlHealth = await mlApi.healthCheck();
      const backendHealth = await backendApi.healthCheck();
      return {
        ml: { status: 'healthy', data: mlHealth },
        backend: { status: 'healthy', data: backendHealth }
      };
    } catch (error) {
      return {
        ml: { status: 'error', error: error.message },
        backend: { status: 'error', error: error.message }
      };
    }
  },

  // Mock data for immediate frontend display
  getMockData() {
    return {
      donorPrediction: {
        success: true,
        timestamp: new Date().toISOString(),
        data: {
          donor_id: "DONOR_001",
          availability_score: 0.85,
          confidence: 0.92,
          prediction: "Available",
          recommendations: [
            "Schedule follow-up call",
            "Send reminder email",
            "Consider incentives"
          ],
          blood_type: "O+",
          location: {
            latitude: 17.3850,
            longitude: 78.4867
          }
        },
        message: "Donor availability prediction completed successfully"
      },
      
      bloodDemand: {
        success: true,
        timestamp: new Date().toISOString(),
        data: {
          blood_type: "O+",
          region: "Hyderabad",
          forecast_periods: 30,
          forecast_values: [120, 135, 110, 150, 140, 160, 130, 145, 155, 125, 140, 150, 135, 160, 145, 130, 155, 140, 150, 135, 160, 145, 130, 155, 140, 150, 135, 160, 145, 130],
          average_demand: 142.5,
          peak_demand: 160,
          trend: "increasing"
        },
        message: "Blood demand forecast completed successfully"
      },
      
      driveLocations: {
        success: true,
        timestamp: new Date().toISOString(),
        data: {
          drive_locations: [
            {
              location: "Downtown Mall",
              latitude: 17.3850,
              longitude: 78.4867,
              expected_donors: 150,
              coverage_radius_km: 5.0
            },
            {
              location: "Community Center",
              latitude: 17.3900,
              longitude: 78.4900,
              expected_donors: 120,
              coverage_radius_km: 4.5
            },
            {
              location: "University Campus",
              latitude: 17.3800,
              longitude: 78.4800,
              expected_donors: 200,
              coverage_radius_km: 3.0
            }
          ],
          total_expected_donors: 470,
          total_coverage_area: 75.4
        },
        message: "Optimal drive locations retrieved successfully"
      },
      
      heatmap: {
        success: true,
        timestamp: new Date().toISOString(),
        data: {
          heatmap_data: [
            { latitude: 17.3850, longitude: 78.4867, donor_density: 85 },
            { latitude: 17.3900, longitude: 78.4900, donor_density: 72 },
            { latitude: 17.3800, longitude: 78.4800, donor_density: 95 },
            { latitude: 17.3950, longitude: 78.4850, donor_density: 68 },
            { latitude: 17.3750, longitude: 78.4850, donor_density: 78 }
          ],
          max_density: 95,
          min_density: 68
        },
        message: "Donor density heatmap retrieved successfully"
      }
    };
  },

  // Hackathon Dataset Integration
  hackathonDataset: {
    // Load and parse hackathon dataset
    async loadDataset() {
      try {
        // Use the real backend API to load the hackathon dataset
        const result = await backendApi.getDataset();
        return result;
      } catch (error) {
        console.error('Error loading hackathon dataset:', error);
        throw new Error('Failed to load hackathon dataset from backend');
      }
    },

    // Analyze hackathon dataset
    async analyzeDataset() {
      try {
        // Use the real backend API to analyze the dataset
        const result = await backendApi.runAnalysis();
        return result;
      } catch (error) {
        console.error('Error analyzing hackathon dataset:', error);
        throw new Error('Failed to analyze dataset from backend');
      }
    },

    // Calculate blood group distribution
    calculateBloodGroupDistribution(data) {
      const distribution = {};
      data.forEach(donor => {
        const bloodGroup = donor.blood_group || 'Unknown';
        distribution[bloodGroup] = (distribution[bloodGroup] || 0) + 1;
      });
      return distribution;
    },

    // Calculate gender distribution
    calculateGenderDistribution(data) {
      const distribution = {};
      data.forEach(donor => {
        const gender = donor.gender || 'Unknown';
        distribution[gender] = (distribution[gender] || 0) + 1;
      });
      return distribution;
    },

    // Calculate eligibility breakdown
    calculateEligibilityBreakdown(data) {
      const breakdown = {};
      data.forEach(donor => {
        const status = donor.eligibility_status || 'Unknown';
        breakdown[status] = (breakdown[status] || 0) + 1;
      });
      return breakdown;
    },

    // Calculate donor type analysis
    calculateDonorTypeAnalysis(data) {
      const analysis = {};
      data.forEach(donor => {
        const type = donor.donor_type || 'Unknown';
        analysis[type] = (analysis[type] || 0) + 1;
      });
      return analysis;
    },

    // Calculate geographic analysis
    calculateGeographicAnalysis(data) {
      const locations = data.filter(donor => donor.latitude && donor.longitude);
      const center = {
        latitude: locations.reduce((sum, d) => sum + d.latitude, 0) / locations.length,
        longitude: locations.reduce((sum, d) => sum + d.longitude, 0) / locations.length
      };
      
      return {
        total_located_donors: locations.length,
        center_coordinates: center,
        coverage_area: "Hyderabad Region"
      };
    },

    // Calculate donation frequency analysis
    calculateDonationFrequencyAnalysis(data) {
      const eligibleDonors = data.filter(donor => donor.eligibility_status === 'eligible');
      const activeDonors = data.filter(donor => donor.status === 'active');
      
      return {
        total_eligible: eligibleDonors.length,
        total_active: activeDonors.length,
        average_donations: data.reduce((sum, d) => sum + (d.donations_till_date || 0), 0) / data.length,
        high_frequency_donors: data.filter(d => (d.donations_till_date || 0) > 5).length
      };
    }
  },

  // Format error messages
  formatErrorMessage(error) {
    if (error.response?.data?.detail) {
      return error.response.data.detail;
    } else if (error.response?.data?.error) {
      return error.response.data.error;
    } else if (error.message) {
      return error.message;
    } else {
      return 'An unexpected error occurred';
    }
  }
};

// Export default API object
export default {
  ml: mlApi,
  backend: backendApi,
  utils: apiUtils
};
