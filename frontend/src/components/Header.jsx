import React from 'react';
import { useLocation, useNavigate } from 'react-router-dom';
import { useTheme } from '../contexts/ThemeContext';
import { useData } from '../contexts/DataContext';

const Header = () => {
  const location = useLocation();
  const navigate = useNavigate();
  const { isDark, toggleTheme } = useTheme();
  const { hasData, clearData } = useData();

  const getBreadcrumbs = () => {
    const path = location.pathname;
    if (path === '/dashboard') return ['Dashboard'];
    if (path === '/dashboard/data') return ['Dashboard', 'Data View'];
    if (path === '/dashboard/analysis') return ['Dashboard', 'Analysis'];
    return ['Dashboard'];
  };

  const breadcrumbs = getBreadcrumbs();

  return (
    <header className="bg-white dark:bg-gray-800 border-b border-gray-200 dark:border-gray-700 px-6 py-4">
      <div className="flex items-center justify-between">
        {/* Left side - Breadcrumbs */}
        <div className="flex items-center space-x-2">
          <button
            onClick={() => navigate('/dashboard')}
            className="text-2xl font-bold bg-gradient-to-r from-blue-600 to-indigo-600 bg-clip-text text-transparent hover:from-blue-700 hover:to-indigo-700 transition-all duration-200"
          >
            JeevanDhara
          </button>
          
          {breadcrumbs.length > 1 && (
            <div className="flex items-center space-x-2 text-gray-400">
              <span>/</span>
              {breadcrumbs.slice(1).map((crumb, index) => (
                <span key={index} className="text-gray-600 dark:text-gray-300">
                  {crumb}
                </span>
              ))}
            </div>
          )}
        </div>

        {/* Right side - Actions */}
        <div className="flex items-center space-x-4">
          {/* Search */}
          <div className="relative">
            <span className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400">🔍</span>
            <input
              type="text"
              placeholder="Search..."
              className="pl-10 pr-4 py-2 bg-gray-100 dark:bg-gray-700 border border-gray-200 dark:border-gray-600 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent dark:text-white dark:placeholder-gray-400"
            />
          </div>

          {/* Notifications */}
          <button className="relative p-2 text-gray-400 hover:text-gray-600 dark:hover:text-gray-300 transition-colors duration-200">
            🔔
            <span className="absolute top-1 right-1 h-2 w-2 bg-red-500 rounded-full"></span>
          </button>

          {/* Theme Toggle */}
          <button
            onClick={toggleTheme}
            className="p-2 rounded-lg bg-gray-100 dark:bg-gray-700 hover:bg-gray-200 dark:hover:bg-gray-600 transition-colors duration-200"
          >
            {isDark ? '🌞' : '🌙'}
          </button>

          {/* Data Actions */}
          {hasData && (
            <div className="flex items-center space-x-2">
              <button
                onClick={clearData}
                className="px-3 py-2 text-sm text-red-600 dark:text-red-400 hover:bg-red-50 dark:hover:bg-red-900/20 rounded-lg border border-red-200 dark:border-red-800 transition-all duration-200"
              >
                Clear Data
              </button>
            </div>
          )}

          {/* Mobile Menu Button */}
          <button className="lg:hidden p-2 rounded-lg bg-gray-100 dark:bg-gray-700 hover:bg-gray-200 dark:hover:bg-gray-600 transition-colors duration-200">
            ☰
          </button>
        </div>
      </div>
    </header>
  );
};

export default Header;
