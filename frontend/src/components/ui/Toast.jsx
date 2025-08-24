import React, { createContext, useContext, useState, useCallback } from 'react';
import { 
  CheckCircleIcon, 
  ExclamationTriangleIcon, 
  InformationCircleIcon,
  XMarkIcon
} from '@heroicons/react/24/outline';

const ToastContext = createContext();

export const useToast = () => {
  const context = useContext(ToastContext);
  if (!context) {
    throw new Error('useToast must be used within a ToastProvider');
  }
  return context;
};

export const toast = {
  success: (message) => window.dispatchEvent(new CustomEvent('toast', { detail: { type: 'success', message } })),
  error: (message) => window.dispatchEvent(new CustomEvent('toast', { detail: { type: 'error', message } })),
  info: (message) => window.dispatchEvent(new CustomEvent('toast', { detail: { type: 'info', message } })),
  warning: (message) => window.dispatchEvent(new CustomEvent('toast', { detail: { type: 'warning', message } }))
};

const ToastItem = ({ type, message, onRemove }) => {
  const icons = {
    success: CheckCircleIcon,
    error: ExclamationTriangleIcon,
    info: InformationCircleIcon,
    warning: ExclamationTriangleIcon
  };

  const colors = {
    success: 'bg-green-50 border-green-200 text-green-800 dark:bg-green-900/20 dark:border-green-800 dark:text-green-400',
    error: 'bg-red-50 border-red-200 text-red-800 dark:bg-red-900/20 dark:border-red-800 dark:text-red-400',
    info: 'bg-blue-50 border-blue-200 text-blue-800 dark:bg-blue-900/20 dark:border-blue-800 dark:text-blue-400',
    warning: 'bg-yellow-50 border-yellow-200 text-yellow-800 dark:bg-yellow-900/20 dark:border-yellow-800 dark:text-yellow-400'
  };

  const Icon = icons[type];

  return (
    <div className={`flex items-center p-4 border rounded-lg shadow-lg ${colors[type]} animate-slide-in`}>
      <Icon className="h-5 w-5 mr-3 flex-shrink-0" />
      <span className="flex-1">{message}</span>
      <button
        onClick={onRemove}
        className="ml-3 p-1 rounded-full hover:bg-black/10 dark:hover:bg-white/10 transition-colors duration-200"
      >
        <XMarkIcon className="h-4 w-4" />
      </button>
    </div>
  );
};

export const ToastContainer = () => {
  const [toasts, setToasts] = useState([]);

  const addToast = useCallback(({ type, message }) => {
    const id = Date.now();
    setToasts(prev => [...prev, { id, type, message }]);
    
    // Auto-remove after 5 seconds
    setTimeout(() => {
      setToasts(prev => prev.filter(toast => toast.id !== id));
    }, 5000);
  }, []);

  const removeToast = useCallback((id) => {
    setToasts(prev => prev.filter(toast => toast.id !== id));
  }, []);

  React.useEffect(() => {
    const handleToast = (event) => {
      addToast(event.detail);
    };

    window.addEventListener('toast', handleToast);
    return () => window.removeEventListener('toast', handleToast);
  }, [addToast]);

  return (
    <div className="fixed top-4 right-4 z-50 space-y-2 max-w-sm">
      {toasts.map(toast => (
        <ToastItem
          key={toast.id}
          type={toast.type}
          message={toast.message}
          onRemove={() => removeToast(toast.id)}
        />
      ))}
    </div>
  );
};
