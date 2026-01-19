import React from 'react';
import ReactDOM from 'react-dom/client';
import App from './App';
import './index.css';

// Set user ID for API calls (in production, use auth)
const userId = localStorage.getItem('userId') || 'test-user-id';
(window as any).userId = userId;

ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>
);
