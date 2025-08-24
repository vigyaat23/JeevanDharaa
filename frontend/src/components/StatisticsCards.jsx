import React from 'react';

const StatisticsCards = ({ data, analysis }) => {
  if (!data || data.length === 0) return null;

  const columns = Object.keys(data[0] || {});
  const numericColumns = columns.filter(col => {
    const sampleValue = data.find(row => row[col] !== null && row[col] !== undefined);
    return sampleValue && !isNaN(Number(sampleValue[col]));
  });

  const stats = [
    {
      title: 'Total Records',
      value: data.length.toLocaleString(),
      change: '+12%',
      changeType: 'positive',
      icon: '📄',
      color: 'from-blue-500 to-blue-600'
    },
    {
      title: 'Data Columns',
      value: columns.length,
      change: '+2',
      changeType: 'positive',
      icon: '📊',
      color: 'from-green-500 to-green-600'
    },
    {
      title: 'Numeric Fields',
      value: numericColumns.length,
      change: `${Math.round((numericColumns.length / columns.length) * 100)}%`,
      changeType: 'neutral',
      icon: '📈',
      color: 'from-purple-500 to-purple-600'
    },
    {
      title: 'Model Accuracy',
      value: analysis?.metrics?.accuracy ? `${(analysis.metrics.accuracy * 100).toFixed(1)}%` : 'N/A',
      change: analysis?.metrics?.accuracy ? '+5.2%' : 'N/A',
      changeType: 'positive',
      icon: '🤖',
      color: 'from-orange-500 to-orange-600'
    }
  ];

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
      {stats.map((stat, index) => (
        <div
          key={index}
          className="bg-white dark:bg-gray-800 rounded-xl p-6 border border-gray-200 dark:border-gray-700 hover:shadow-lg transition-all duration-200"
        >
          <div className="flex items-center justify-between mb-4">
            <div className={`w-12 h-12 bg-gradient-to-r ${stat.color} rounded-xl flex items-center justify-center`}>
              <span className="text-2xl">{stat.icon}</span>
            </div>
            {stat.change !== 'N/A' && (
              <span className={`text-sm font-medium px-2 py-1 rounded-full ${
                stat.changeType === 'positive'
                  ? 'bg-green-100 text-green-800 dark:bg-green-900/20 dark:text-green-400'
                  : stat.changeType === 'negative'
                  ? 'bg-red-100 text-red-800 dark:bg-red-900/20 dark:text-red-400'
                  : 'bg-gray-100 text-gray-800 dark:bg-gray-700 dark:text-gray-300'
              }`}>
                {stat.change}
              </span>
            )}
          </div>
          
          <h3 className="text-sm font-medium text-gray-600 dark:text-gray-400 mb-1">
            {stat.title}
          </h3>
          <p className="text-2xl font-bold text-gray-900 dark:text-white">
            {stat.value}
          </p>
        </div>
      ))}
    </div>
  );
};

export default StatisticsCards;
