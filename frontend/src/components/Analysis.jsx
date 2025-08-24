import React from 'react';
import { useData } from '../contexts/DataContext';

const Analysis = () => {
  const { data, analysis, hasData, runDataAnalysis, loading } = useData();

  if (!hasData) {
    return (
      <div className="p-6 text-center">
        <h2 className="text-2xl font-bold text-gray-900 dark:text-white mb-4">
          No Data Available
        </h2>
        <p className="text-gray-600 dark:text-gray-400">
          Please load data first to run analysis.
        </p>
      </div>
    );
  }

  return (
    <div className="p-6 space-y-6">
      <h1 className="text-3xl font-bold text-gray-900 dark:text-white">
        Data Analysis
      </h1>
      
      <div className="grid lg:grid-cols-2 gap-6">
        {/* Analysis Controls */}
        <div className="bg-white dark:bg-gray-800 rounded-xl p-6 border border-gray-200 dark:border-gray-700">
          <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">
            Run Analysis
          </h3>
          <p className="text-gray-600 dark:text-gray-400 mb-4">
            Execute machine learning algorithms on your dataset to discover patterns and insights.
          </p>
          <button
            onClick={runDataAnalysis}
            disabled={loading}
            className="px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50 transition-colors duration-200 font-medium"
          >
            {loading ? 'Running Analysis...' : 'Start Analysis'}
          </button>
        </div>

        {/* Dataset Info */}
        <div className="bg-white dark:bg-gray-800 rounded-xl p-6 border border-gray-200 dark:border-gray-700">
          <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">
            Dataset Information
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
              <span className="text-gray-600 dark:text-gray-400">Data Type</span>
              <span className="font-medium text-gray-900 dark:text-white">
                CSV Dataset
              </span>
            </div>
          </div>
        </div>
      </div>

      {/* Analysis Results */}
      {analysis && (
        <div className="bg-white dark:bg-gray-800 rounded-xl p-6 border border-gray-200 dark:border-gray-700">
          <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">
            Analysis Results
          </h3>
          <div className="grid md:grid-cols-2 gap-6">
            {analysis.metrics && (
              <div>
                <h4 className="font-medium text-gray-700 dark:text-gray-300 mb-3">Model Metrics</h4>
                <div className="space-y-2">
                  {Object.entries(analysis.metrics).map(([key, value]) => (
                    <div key={key} className="flex justify-between">
                      <span className="text-gray-600 dark:text-gray-400 capitalize">
                        {key.replace(/([A-Z])/g, ' $1').trim()}
                      </span>
                      <span className="font-medium text-gray-900 dark:text-white">
                        {typeof value === 'number' ? value.toFixed(4) : value}
                      </span>
                    </div>
                  ))}
                </div>
              </div>
            )}
            
            {analysis.insights && (
              <div>
                <h4 className="font-medium text-gray-700 dark:text-gray-300 mb-3">Key Insights</h4>
                <ul className="space-y-2">
                  {analysis.insights.map((insight, index) => (
                    <li key={index} className="text-gray-600 dark:text-gray-400">
                      • {insight}
                    </li>
                  ))}
                </ul>
              </div>
            )}
          </div>
        </div>
      )}

      {/* No Analysis Yet */}
      {!analysis && hasData && (
        <div className="bg-gradient-to-r from-gray-50 to-blue-50 dark:from-gray-800 dark:to-gray-700 rounded-2xl p-8 text-center">
          <h2 className="text-2xl font-bold text-gray-900 dark:text-white mb-4">
            Ready for Analysis
          </h2>
          <p className="text-gray-600 dark:text-gray-400 mb-6 max-w-2xl mx-auto">
            Your dataset is loaded and ready for analysis. Click the "Start Analysis" button above to begin processing your data with our machine learning algorithms.
          </p>
        </div>
      )}
    </div>
  );
};

export default Analysis;
