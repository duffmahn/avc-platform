import React, { useState } from 'react';
import App from './App';

const styles = {
  container: {
    minHeight: '100vh',
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'center',
    backgroundColor: '#1a365d',
  },
  box: {
    backgroundColor: 'white',
    padding: '3rem',
    borderRadius: '8px',
    boxShadow: '0 4px 6px rgba(0,0,0,0.1)',
    textAlign: 'center',
    maxWidth: '400px',
    width: '90%',
  },
  title: {
    fontSize: '1.8rem',
    color: '#1a365d',
    marginBottom: '0.5rem',
  },
  subtitle: {
    color: '#666',
    marginBottom: '2rem',
  },
  input: {
    width: '100%',
    padding: '0.75rem',
    fontSize: '1rem',
    border: '2px solid #e2e8f0',
    borderRadius: '4px',
    marginBottom: '1rem',
    textAlign: 'center',
    letterSpacing: '0.2rem',
  },
  button: {
    width: '100%',
    padding: '0.75rem',
    backgroundColor: '#3182ce',
    color: 'white',
    border: 'none',
    borderRadius: '4px',
    fontSize: '1rem',
    cursor: 'pointer',
  },
  error: {
    color: '#e53e3e',
    marginTop: '1rem',
  },
  hint: {
    color: '#999',
    fontSize: '0.85rem',
    marginTop: '1.5rem',
  },
};

const DEMO_PASSWORD = 'avc2024'; // Simple password for demo

const ProtectedApp = () => {
  const [authenticated, setAuthenticated] = useState(false);
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');

  const handleSubmit = (e) => {
    e.preventDefault();
    if (password === DEMO_PASSWORD) {
      setAuthenticated(true);
    } else {
      setError('Incorrect password');
    }
  };

  if (authenticated) {
    return <App />;
  }

  return (
    <div style={styles.container}>
      <div style={styles.box}>
        <h1 style={styles.title}>AVC Platform</h1>
        <p style={styles.subtitle}>Secured lending for classic cars</p>
        
        <form onSubmit={handleSubmit}>
          <input
            type="password"
            placeholder="Enter demo password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            style={styles.input}
            autoFocus
          />
          <button type="submit" style={styles.button}>
            Access Demo
          </button>
        </form>
        
        {error && <div style={styles.error}>{error}</div>}
        
        <p style={styles.hint}>
          This is a demo environment.<br />
          Password: <code>avc2024</code>
        </p>
      </div>
    </div>
  );
};

export default ProtectedApp;
