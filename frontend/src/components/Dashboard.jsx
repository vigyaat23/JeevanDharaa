import React, { useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useData } from '../contexts/DataContext';
import StatisticsCards from './StatisticsCards';
import LoadingSpinner from './ui/LoadingSpinner';

const Dashboard = () => {
  const navigate = useNavigate();
  const { data, analysis, hasData, loadData, runDataAnalysis, loading } = useData();

  useEffect(() => {
    if (!hasData) {
      loadData();
    }
  }, [hasData, loadData]);

  const quickActions = [
    {
      title: 'View Data',
      description: 'Explore your dataset with interactive tables',
      icon: '📊',
      href: '/dashboard/data',
      color: 'from-blue-500 to-blue-600'
    },
    {
      title: 'Run Analysis',
      description: 'Execute ML algorithms and get insights',
      icon: '🤖',
      href: '/dashboard/analysis',
      color: 'from-green-500 to-green-600'
    },
    {
      title: 'Export Results',
      description: 'Download analysis results in multiple formats',
      icon: '📄',
      href: '/dashboard/export',
      color: 'from-purple-500 to-purple-600'
    }
  ];

  const recentActivity = [
    {
      action: 'Data loaded',
      timestamp: '2 minutes ago',
      status: 'success'
    },
    {
      action: 'Analysis completed',
      timestamp: '1 hour ago',
      status: 'success'
    },
    {
      action: 'Model training',
      timestamp: '3 hours ago',
      status: 'success'
    }
  ];

  if (loading && !hasData) {
    return (
      <div className="flex items-center justify-center h-64">
        <LoadingSpinner size="lg" />
      </div>
    );
  }

  return (
    <div className="p-6 space-y-6">
      {/* Welcome Header */}
      <div className="bg-gradient-to-r from-blue-600 to-indigo-600 rounded-2xl p-8 text-white">
        <h1 className="text-3xl font-bold mb-2">Welcome to JeevanDhara</h1>
        <p className="text-blue-100 text-lg">
          Your advanced analytics platform for data-driven insights
        </p>
      </div>

      {/* Statistics Cards */}
      {hasData && <StatisticsCards data={data} analysis={analysis} />}

      {/* Quick Actions */}
      <div className="grid md:grid-cols-3 gap-6">
        {quickActions.map((action, index) => (
          <div
            key={index}
            className="bg-white dark:bg-gray-800 rounded-xl p-6 border border-gray-200 dark:border-gray-700 hover:shadow-lg transition-all duration-200 cursor-pointer group"
            onClick={() => navigate(action.href)}
          >
            <div className={`w-12 h-12 bg-gradient-to-r ${action.color} rounded-xl flex items-center justify-center mb-4 group-hover:scale-110 transition-transform duration-200`}>
              <span className="text-2xl">{action.icon}</span>
            </div>
            <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-2">
              {action.title}
            </h3>
            <p className="text-gray-600 dark:text-gray-400 text-sm mb-4">
              {action.description}
            </p>
            <div className="flex items-center text-blue-600 dark:text-blue-400 group-hover:text-blue-700 dark:group-hover:text-blue-300 transition-colors duration-200">
              <span className="text-sm font-medium">Get Started</span>
              <span className="ml-2 group-hover:translate-x-1 transition-transform duration-200">→</span>
            </div>
          </div>
        ))}
      </div>

      {/* Data Overview */}
      {hasData && (
        <div className="grid lg:grid-cols-2 gap-6">
          {/* Dataset Info */}
          <div className="bg-white dark:bg-gray-800 rounded-xl p-6 border border-gray-200 dark:border-gray-700">
            <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-4 flex items-center">
              <span className="mr-2">📄</span>
              Dataset Overview
            </h3>
            <div className="space-y-3">
              <div className="flex justify-between">
                <span className="text-gray-600 dark:text-gray-400">Total Records</span>
                <span className="font-medium text-gray-900 dark:text-white">
                  {data.length.toLocaleString()}
                </span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-600 dark:text-gray-400">Columns</span>
                <span className="font-medium text-gray-900 dark:text-white">
                  {data.length > 0 ? Object.keys(data[0]).length : 0}
                </span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-600 dark:text-gray-400">Last Updated</span>
                <span className="font-medium text-gray-900 dark:text-white">
                  Just now
                </span>
              </div>
            </div>
          </div>

          {/* Recent Activity */}
          <div className="bg-white dark:bg-gray-800 rounded-xl p-6 border border-gray-200 dark:border-gray-700">
            <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-4 flex items-center">
              <span className="mr-2">📈</span>
              Recent Activity
            </h3>
            <div className="space-y-3">
              {recentActivity.map((activity, index) => (
                <div key={index} className="flex items-center justify-between">
                  <div className="flex items-center space-x-3">
                    <div className={`w-2 h-2 rounded-full ${
                      activity.status === 'success' ? 'bg-green-500' : 'bg-gray-400'
                    }`} />
                    <span className="text-gray-700 dark:text-gray-300">
                      {activity.action}
                    </span>
                  </div>
                  <span className="text-sm text-gray-500 dark:text-gray-400">
                    {activity.timestamp}
                  </span>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}

      {/* Get Started Section */}
      {!hasData && (
        <div className="bg-gradient-to-r from-gray-50 to-blue-50 dark:from-gray-800 dark:to-gray-700 rounded-2xl p-8 text-center">
          <h2 className="text-2xl font-bold text-gray-900 dark:text-white mb-4">
            Ready to Get Started?
          </h2>
          <p className="text-gray-600 dark:text-gray-400 mb-6 max-w-2xl mx-auto">
            Upload your CSV file or load existing data to begin your analysis journey. 
            Our platform will automatically process your data and provide powerful insights.
          </p>
          <button
            onClick={() => navigate('/')}
            className="px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors duration-200 font-medium"
          >
            Load Your Data
          </button>
        </div>
      )}
    </div>
  );
};

export default Dashboard;
