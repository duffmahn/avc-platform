import React from 'react';
import ReactDOM from 'react-dom/client';
import ProtectedApp from './ProtectedApp';

const root = ReactDOM.createRoot(document.getElementById('root'));
root.render(
  <React.StrictMode>
    <ProtectedApp />
  </React.StrictMode>
);
