import React, { useState } from 'react';
import './UserLogin.css';

export default function UserLogin({ currentUserId, onLogin }) {
  const [inputValue, setInputValue] = useState(currentUserId || '');

  const handleSubmit = (e) => {
    e.preventDefault();
    const id = parseInt(inputValue, 10);
    if (!isNaN(id) && id > 0) {
      onLogin(id);
    }
  };

  return (
    <div className="user-login-container glass fade-in">
      <div className="login-header">
        <span className="login-icon">●</span>
        <div className="login-info">
          <span className="login-label">Current Session</span>
          <span className="login-status">
            {currentUserId ? `User ID: #${currentUserId}` : 'Guest (No Personalization)'}
          </span>
        </div>
      </div>
      <form className="login-form" onSubmit={handleSubmit}>
        <input 
          type="number" 
          min="1"
          placeholder="Enter User ID (1-610)..." 
          className="login-input"
          value={inputValue}
          onChange={(e) => setInputValue(e.target.value)}
        />
        <button type="submit" className="login-submit-btn">Login</button>
      </form>
      <div className="login-hints">
        <p className="login-hints-title">Try these profiles based on favorite genres:</p>
        <ul className="login-hints-list">
          <li onClick={() => setInputValue(1)}><span>👤 ID 1:</span> Action, Adventure, Comedy</li>
          <li onClick={() => setInputValue(4)}><span>👤 ID 4:</span> Drama, Comedy, Romance</li>
          <li onClick={() => setInputValue(15)}><span>👤 ID 15:</span> Sci-Fi, Drama, Adventure</li>
          <li onClick={() => setInputValue(42)}><span>👤 ID 42:</span> Drama, Comedy, Thriller</li>
          <li onClick={() => setInputValue(105)}><span>👤 ID 105:</span> Drama, Comedy, Crime</li>
        </ul>
      </div>
    </div>
  );
}
