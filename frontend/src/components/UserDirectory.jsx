import React, { useState, useEffect } from 'react';
import './UserDirectory.css';

export default function UserDirectory({ onUserSelect }) {
  const [users, setUsers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    async function fetchUsers() {
      try {
        const response = await fetch(`${import.meta.env.VITE_API_BASE_URL}/users/genres`);
        if (!response.ok) {
          throw new Error("Failed to fetch user directory");
        }
        const data = await response.json();
        setUsers(data.users || []);
      } catch (err) {
        console.error(err);
        setError("Could not load user directory. Ensure the backend is running.");
      } finally {
        setLoading(false);
      }
    }

    fetchUsers();
  }, []);

  if (loading) {
    return <div className="directory-message glass fade-in">Loading user directory...</div>;
  }

  if (error) {
    return <div className="directory-message glass fade-in" style={{borderColor: 'rgba(239, 68, 68, 0.4)'}}>{error}</div>;
  }

  return (
    <div className="user-directory-container fade-in">
      <h2 className="directory-title">User Directory</h2>
      <p className="directory-subtitle">Explore all simulated users and their top favorite genres based on high ratings.</p>
      
      <div className="users-grid">
        {users.map(user => (
          <div key={user.userId} className="user-card glass" onClick={() => onUserSelect(user.userId)}>
            <div className="user-avatar">👤 {user.userId}</div>
            <div className="user-genres">
              {user.topGenres.map((genre, i) => (
                <span key={i} className="genre-badge">{genre}</span>
              ))}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
