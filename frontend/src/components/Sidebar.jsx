import React, { useState } from 'react';
import { useLocation, useNavigate } from 'react-router-dom';
import { useData } from '../contexts/DataContext';

const Sidebar = () => {
  const [collapsed, setCollapsed] = useState(false);
  const location = useLocation();
  const navigate = useNavigate();
  const { hasData } = useData();

  const navigation = [
    {
      name: 'Dashboard',
      href: '/dashboard',
      icon: '🏠',
      current: location.pathname === '/dashboard'
    },
    {
      name: 'Data View',
      href: '/dashboard/data',
      icon: '📊',
      current: location.pathname === '/dashboard/data',
      disabled: !hasData
    },
    {
      name: 'Analysis',
      href: '/dashboard/analysis',
      icon: '📈',
      current: location.pathname === '/dashboard/analysis',
      disabled: !hasData
    },
    {
      name: 'ML Features',
      href: '/dashboard/ml',
      icon: '🤖',
      current: location.pathname === '/dashboard/ml'
    },
    {
      name: 'Settings',
      href: '/dashboard/settings',
      icon: '⚙️',
      current: location.pathname === '/dashboard/settings'
    },
    {
      name: 'Help',
      href: '/dashboard/help',
      icon: '❓',
      current: location.pathname === '/dashboard/help'
    }
  ];

  const handleNavigation = (href) => {
    navigate(href);
  };

  return (
    <div className={`bg-white dark:bg-gray-800 border-r border-gray-200 dark:border-gray-700 transition-all duration-300 ${
      collapsed ? 'w-16' : 'w-64'
    }`}>
      {/* Toggle Button */}
      <div className="flex justify-end p-4">
        <button
          onClick={() => setCollapsed(!collapsed)}
          className="p-2 rounded-lg bg-gray-100 dark:bg-gray-700 hover:bg-gray-200 dark:hover:bg-gray-600 transition-colors duration-200"
        >
          {collapsed ? '▶️' : '◀️'}
        </button>
      </div>

      {/* Navigation */}
      <nav className="px-4 pb-4">
        <ul className="space-y-2">
          {navigation.map((item) => {
            return (
              <li key={item.name}>
                <button
                  onClick={() => !item.disabled && handleNavigation(item.href)}
                  disabled={item.disabled}
                  className={`w-full flex items-center px-3 py-2 text-sm font-medium rounded-lg transition-all duration-200 ${
                    item.current
                      ? 'bg-blue-100 dark:bg-blue-900/30 text-blue-700 dark:text-blue-300'
                      : 'text-gray-700 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-700'
                  } ${
                    item.disabled
                      ? 'opacity-50 cursor-not-allowed'
                      : 'cursor-pointer'
                  }`}
                >
                  <span className={`text-lg ${
                    collapsed ? 'mx-auto' : 'mr-3'
                  }`}>{item.icon}</span>
                  {!collapsed && (
                    <span className="truncate">{item.name}</span>
                  )}
                </button>
              </li>
            );
          })}
        </ul>
      </nav>

      {/* Data Status */}
      {!collapsed && (
        <div className="px-4 py-4 border-t border-gray-200 dark:border-gray-700">
          <div className="flex items-center space-x-2">
            <div className={`w-2 h-2 rounded-full ${
              hasData ? 'bg-green-500' : 'bg-gray-400'
            }`} />
            <span className="text-sm text-gray-600 dark:text-gray-400">
              {hasData ? 'Data Loaded' : 'No Data'}
            </span>
          </div>
        </div>
      )}
    </div>
  );
};

export default Sidebar;
