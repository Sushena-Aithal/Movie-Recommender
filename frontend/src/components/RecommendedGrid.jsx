import React, { useState, useEffect } from 'react';
import MovieCard from './MovieCard';
import './RecommendedGrid.css';

export default function RecommendedGrid({ userId, onMovieSelect }) {
  const [recommendations, setRecommendations] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [alpha, setAlpha] = useState(0.6);

  useEffect(() => {
    if (!userId) {
      setRecommendations([]);
      setError(null);
      return;
    }

    async function fetchRecommendations() {
      setLoading(true);
      setError(null);
      try {
        const response = await fetch(`${import.meta.env.VITE_API_BASE_URL}/recommend/user/${userId}?n=20&alpha=${alpha}`);
        if (!response.ok) {
          throw new Error("API responded with an error");
        }
        const data = await response.json();
        const recs = data.recommendations || [];
        setRecommendations(recs);
        if (recs.length === 0) {
          setError("No recommendations could be generated for this user.");
        }
      } catch (err) {
        console.error("Error fetching personalized recommendations:", err);
        setError("Our servers are currently unreachable. Please ensure the Backend API is running.");
      } finally {
        setLoading(false);
      }
    }

    fetchRecommendations();
  }, [userId, alpha]);

  if (!userId) {
    return (
      <div className="grid-placeholder glass fade-in">
        <h2>Welcome to the Recommendation Engine!</h2>
        <p style={{ marginTop: '10px' }}>Please login with a User ID (1-610) to view your personalized Collaborative Filtering recommendations.</p>
      </div>
    );
  }

  if (loading) {
    return <div className="grid-placeholder glass">Analyzing your viewing history and crunching the Matrix Factorization algorithm...</div>;
  }

  if (error) {
    return (
      <div className="grid-placeholder glass" style={{ borderColor: 'rgba(239, 68, 68, 0.4)' }}>
        <h3 style={{ color: '#fca5a5', marginBottom: '10px' }}>⚠️ System Alert</h3>
        <p>{error}</p>
      </div>
    );
  }

  return (
    <div className="recommended-grid-container fade-in">
      <div className="grid-header">
        <h2 className="grid-title">Recommended for You</h2>
        <div className="alpha-slider-container glass">
          <label htmlFor="alpha-slider" style={{textAlign: 'center'}}>
            Algorithm Blend: <span style={{fontWeight: 'bold', color: 'var(--accent-purple)'}}>{alpha}</span>
          </label>
          <div className="slider-labels">
            <span style={{fontSize: '0.85rem', color: 'var(--text-muted)'}}>Content</span>
            <input 
              id="alpha-slider" 
              type="range" 
              min="0" 
              max="1" 
              step="0.1" 
              value={alpha} 
              onChange={(e) => setAlpha(parseFloat(e.target.value))}
              style={{margin: '0 15px', cursor: 'pointer', flex: 1}}
            />
            <span style={{fontSize: '0.85rem', color: 'var(--text-muted)'}}>Behavior (CF)</span>
          </div>
        </div>
      </div>
      <div className="movies-grid">
        {recommendations.map(movie => (
          <MovieCard key={movie.movieId} movie={movie} onClick={onMovieSelect} />
        ))}
      </div>
    </div>
  );
}
