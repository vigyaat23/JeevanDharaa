import React, { useState, useEffect, useRef } from 'react';
import { mlApi, apiUtils } from '../../api/mlApi';
import LoadingSpinner from '../ui/LoadingSpinner';
import { toast } from '../ui/Toast';

const GoogleMapsIntegration = () => {
  const mapRef = useRef(null);
  const [map, setMap] = useState(null);
  const [loading, setLoading] = useState(false);
  const [useMockData, setUseMockData] = useState(false);
  const [error, setError] = useState(null);
  const [success, setSuccess] = useState(null);
  
  const [controls, setControls] = useState({
    region: 'Hyderabad',
    bloodTypeFilter: '',
    radius: 5.0,
    maxDrives: 10,
    minPopulation: 1000
  });

  const [mapData, setMapData] = useState({
    heatmap: null,
    driveLocations: []
  });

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

  // Initialize Google Maps
  useEffect(() => {
    const initMap = () => {
      if (window.google && !map) {
        const defaultCenter = { lat: 17.3850, lng: 78.4867 }; // Hyderabad
        
        const newMap = new window.google.maps.Map(mapRef.current, {
          center: defaultCenter,
          zoom: 12,
          mapTypeId: 'roadmap',
          styles: [
            {
              featureType: 'poi',
              elementType: 'labels',
              stylers: [{ visibility: 'off' }]
            }
          ]
        });

        setMap(newMap);
      }
    };

    // Load Google Maps script
    if (!window.google) {
      const script = document.createElement('script');
      script.src = `https://maps.googleapis.com/maps/api/js?key=${process.env.REACT_APP_GOOGLE_MAPS_API_KEY}&libraries=visualization`;
      script.async = true;
      script.defer = true;
      script.onload = initMap;
      document.head.appendChild(script);
    } else {
      initMap();
    }
  }, [map]);

  const handleControlChange = (name, value) => {
    setControls(prev => ({
      ...prev,
      [name]: value
    }));
  };

  const loadHeatmapData = async () => {
    setLoading(true);
    setError(null);

    try {
      let result;
      
      if (useMockData) {
        // Use mock data when API is not available
        const mockData = apiUtils.getMockData();
        result = mockData.heatmap;
        toast.success('Heatmap loaded using mock data');
      } else {
        // Try real API first
        try {
          result = await mlApi.getDonorDensityHeatmap(
            controls.region,
            controls.radius,
            controls.bloodTypeFilter
          );
          toast.success('Heatmap data loaded successfully!');
        } catch (apiError) {
          console.log('API failed, falling back to mock data:', apiError.message);
          const mockData = apiUtils.getMockData();
          result = mockData.heatmap;
          setUseMockData(true);
          toast.info('API unavailable, showing mock heatmap');
        }
      }

      // Process heatmap data
      if (result.data.heatmap_data && map) {
        const heatmapData = result.data.heatmap_data.map(point => ({
          location: new window.google.maps.LatLng(point.latitude, point.longitude),
          weight: point.donor_density
        }));

        const heatmap = new window.google.maps.visualization.HeatmapLayer({
          data: heatmapData,
          map: map,
          radius: 50,
          opacity: 0.6
        });

        setMapData(prev => ({ ...prev, heatmap }));
      }
    } catch (error) {
      setError(error.message || 'Failed to load heatmap data');
      toast.error(error.message || 'Failed to load heatmap data');
    } finally {
      setLoading(false);
    }
  };

  const loadDriveLocations = async () => {
    setLoading(true);
    setError(null);

    try {
      let result;
      
      if (useMockData) {
        // Use mock data when API is not available
        const mockData = apiUtils.getMockData();
        result = mockData.driveLocations;
        toast.success('Drive locations loaded using mock data');
      } else {
        // Try real API first
        try {
          result = await mlApi.getOptimalDriveLocations(
            controls.region,
            controls.maxDrives,
            controls.minPopulation,
            controls.bloodTypeFilter
          );
          toast.success('Drive locations loaded successfully!');
        } catch (apiError) {
          console.log('API failed, falling back to mock data:', apiError.message);
          const mockData = apiUtils.getMockData();
          result = mockData.driveLocations;
          setUseMockData(true);
          toast.info('API unavailable, showing mock drive locations');
        }
      }

      // Process drive location data
      if (result.data.drive_locations && map) {
        // Clear existing markers
        setMapData(prev => ({ ...prev, driveLocations: [] }));

        const newMarkers = result.data.drive_locations.map(location => {
          const marker = new window.google.maps.Marker({
            position: { lat: location.latitude, lng: location.longitude },
            map: map,
            title: location.location,
            icon: {
              url: 'data:image/svg+xml;charset=UTF-8,' + encodeURIComponent(`
                <svg width="24" height="24" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                  <circle cx="12" cy="12" r="10" fill="#DC2626" stroke="white" stroke-width="2"/>
                  <text x="12" y="16" text-anchor="middle" fill="white" font-size="12" font-weight="bold">🩸</text>
                </svg>
              `),
              scaledSize: new window.google.maps.Size(24, 24)
            }
          });

          const infoWindow = new window.google.maps.InfoWindow({
            content: `
              <div class="p-2">
                <h3 class="font-bold text-lg">${location.location}</h3>
                <p><strong>Expected Donors:</strong> ${location.expected_donors}</p>
                <p><strong>Coverage Radius:</strong> ${location.coverage_radius_km} km</p>
                <p><strong>Coordinates:</strong> ${location.latitude.toFixed(4)}, ${location.longitude.toFixed(4)}</p>
              </div>
            `
          });

          marker.addListener('click', () => {
            infoWindow.open(map, marker);
          });

          return marker;
        });

        setMapData(prev => ({ ...prev, driveLocations: newMarkers }));
      }
    } catch (error) {
      setError(error.message || 'Failed to load drive locations');
      toast.error(error.message || 'Failed to load drive locations');
    } finally {
      setLoading(false);
    }
  };

  const bloodTypes = ['', 'O+', 'O-', 'A+', 'A-', 'B+', 'B-', 'AB+', 'AB-'];
  const regions = ['Hyderabad', 'Mumbai', 'Delhi', 'Bangalore', 'Chennai', 'Kolkata'];

  return (
    <div className="space-y-6">
      <div className="bg-purple-50 border border-purple-200 rounded-lg p-4">
        <h3 className="text-lg font-semibold text-purple-800 mb-2">
          🗺️ Geospatial ML Features
        </h3>
        <p className="text-purple-700">
          {useMockData 
            ? 'Using mock data (API unavailable) - All features working'
            : 'Interactive maps with donor density heatmaps and optimal drive locations'
          }
        </p>
      </div>

      {/* Controls */}
      <div className="bg-white border border-gray-200 rounded-lg p-6">
        <h4 className="text-lg font-medium text-gray-900 mb-4">Map Controls</h4>
        
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Region
            </label>
            <select
              value={controls.region}
              onChange={(e) => handleControlChange('region', e.target.value)}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-purple-500"
            >
              {regions.map(region => (
                <option key={region} value={region}>{region}</option>
              ))}
            </select>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Blood Type Filter
            </label>
            <select
              value={controls.bloodTypeFilter}
              onChange={(e) => handleControlChange('bloodTypeFilter', e.target.value)}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-purple-500"
            >
              {bloodTypes.map(type => (
                <option key={type} value={type}>{type || 'All Types'}</option>
              ))}
            </select>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Radius (km)
            </label>
            <input
              type="number"
              value={controls.radius}
              onChange={(e) => handleControlChange('radius', parseFloat(e.target.value))}
              min="1"
              max="50"
              step="0.5"
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-purple-500"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Max Drives
            </label>
            <input
              type="number"
              value={controls.maxDrives}
              onChange={(e) => handleControlChange('maxDrives', parseInt(e.target.value))}
              min="1"
              max="20"
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-purple-500"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Min Population
            </label>
            <input
              type="number"
              value={controls.minPopulation}
              onChange={(e) => handleControlChange('minPopulation', parseInt(e.target.value))}
              min="100"
              max="10000"
              step="100"
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-purple-500"
            />
          </div>
        </div>

        <div className="flex space-x-4 mt-4">
          <button
            onClick={loadHeatmapData}
            disabled={loading}
            className="bg-purple-600 text-white py-2 px-4 rounded-md hover:bg-purple-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
          >
            {loading ? <LoadingSpinner size="sm" /> : 'Load Heatmap'}
          </button>

          <button
            onClick={loadDriveLocations}
            disabled={loading}
            className="bg-red-600 text-white py-2 px-4 rounded-md hover:bg-red-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
          >
            {loading ? <LoadingSpinner size="sm" /> : 'Load Drive Locations'}
          </button>
        </div>
      </div>

      {/* Google Maps Container */}
      <div className="bg-white border border-gray-200 rounded-lg p-6">
        <h4 className="text-lg font-medium text-gray-900 mb-4">Interactive Map</h4>
        
        <div 
          ref={mapRef} 
          className="w-full h-96 rounded-lg border border-gray-300"
          style={{ minHeight: '400px' }}
        >
          {!map && (
            <div className="flex items-center justify-center h-full bg-gray-100 rounded-lg">
              <div className="text-center">
                <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-purple-600 mx-auto mb-2"></div>
                <p className="text-gray-600">Loading Google Maps...</p>
              </div>
            </div>
          )}
        </div>

        <div className="mt-4 text-sm text-gray-600">
          <p><strong>Map Features:</strong></p>
          <ul className="list-disc list-inside ml-4 space-y-1">
            <li>🟠 <strong>Heatmap:</strong> Shows donor density across the region</li>
            <li>🩸 <strong>Drive Locations:</strong> Optimal blood drive locations with info windows</li>
            <li>📍 <strong>Interactive:</strong> Click markers for detailed information</li>
          </ul>
        </div>
      </div>

      {/* Toast Messages */}
      {error && (
        <div className="bg-red-50 border border-red-200 text-red-800 rounded-lg p-4">
          <div className="flex items-center justify-between">
            <span>{error}</span>
            <button
              onClick={() => setError(null)}
              className="text-red-600 hover:text-red-800"
            >
              ✕
            </button>
          </div>
        </div>
      )}
      
      {success && (
        <div className="bg-green-50 border border-green-200 text-green-800 rounded-lg p-4">
          <div className="flex items-center justify-between">
            <span>{success}</span>
            <button
              onClick={() => setSuccess(null)}
              className="text-green-600 hover:text-green-800"
            >
              ✕
            </button>
          </div>
        </div>
      )}
    </div>
  );
};

export default GoogleMapsIntegration;
