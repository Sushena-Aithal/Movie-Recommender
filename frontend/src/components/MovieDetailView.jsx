import React, { useState, useEffect } from 'react';
import MovieCarousel from './MovieCarousel';
import './MovieDetailView.css';

export default function MovieDetailView({ movieId, userId, onMovieSelect, onBack }) {
  const [movie, setMovie] = useState(null);
  const [recommendations, setRecommendations] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [alpha, setAlpha] = useState(0.6);

  useEffect(() => {
    async function fetchData() {
      setLoading(true);
      setError(null);
      try {
        // Fetch movie details
        const detailRes = await fetch(`${import.meta.env.VITE_API_BASE_URL}/movies/${movieId}`);
        if (!detailRes.ok) throw new Error("Failed to fetch movie details");
        const detailData = await detailRes.json();
        setMovie(detailData);

        // Fetch recommendations (Hybrid if logged in, otherwise Content-only)
        let recRes;
        if (userId) {
          recRes = await fetch(`${import.meta.env.VITE_API_BASE_URL}/recommend/user/${userId}?movie_id=${movieId}&n=15&alpha=${alpha}`);
        } else {
          recRes = await fetch(`${import.meta.env.VITE_API_BASE_URL}/recommend/content/${movieId}?n=15`);
        }
        if (!recRes.ok) throw new Error("Failed to fetch recommendations");
        const recData = await recRes.json();
        setRecommendations(recData.recommendations || []);
      } catch (err) {
        console.error("Error fetching movie data:", err);
        setError("Our recommendation engine is currently offline. Please try again later.");
      } finally {
        setLoading(false);
      }
    }
    
    if (movieId) fetchData();
  }, [movieId, userId, alpha]);

  if (loading) return <div className="loading-screen glass fade-in" style={{margin: "100px auto", maxWidth: "600px", padding: "50px", borderRadius: "20px", textAlign: "center"}}>Loading cinematic experience...</div>;
  
  if (error) {
    return (
      <div className="movie-detail-view fade-in">
        <button className="back-btn glass" onClick={onBack}>&larr; Back to Home</button>
        <div className="error-screen glass" style={{ borderColor: 'rgba(239, 68, 68, 0.4)', margin: "40px auto", padding: "50px", borderRadius: "20px", textAlign: "center" }}>
          <h2 style={{ color: '#fca5a5', marginBottom: '15px' }}>⚠️ Cinematic Database Error</h2>
          <p style={{ color: 'var(--text-main)'}}>{error}</p>
        </div>
      </div>
    );
  }
  
  if (!movie) return <div className="error-screen glass" style={{margin: "100px auto", maxWidth: "600px", padding: "50px", borderRadius: "20px", textAlign: "center"}}>Movie not found in the database.</div>;

  return (
    <div className="movie-detail-view fade-in">
      <button className="back-btn glass" onClick={onBack}>&larr; Back to Home</button>
      
      <div className="movie-detail-hero glass">
        <img src={movie.poster_url} alt={movie.title} className="detail-poster" />
        <div className="detail-info">
          <h1 className="detail-title">{movie.title}</h1>
          <div className="detail-genres">
            {movie.genres && movie.genres.map((g, i) => <span key={i} className="genre-tag large">{g}</span>)}
          </div>
          <p className="detail-description">
            Experience the magic of {movie.title}. Based on its unique thematic profile, 
            our Content-Based engine has mathematically analyzed its metadata and found 
            the most semantically similar films in our catalog.
          </p>
        </div>
      </div>

      <div className="recommendations-section">
        {userId && (
          <div className="alpha-slider-container glass" style={{margin: '0 auto 30px', maxWidth: '600px'}}>
            <label htmlFor="detail-alpha-slider" style={{textAlign: 'center'}}>
              Algorithm Blend: <span style={{fontWeight: 'bold', color: 'var(--accent-blue)'}}>{alpha}</span>
            </label>
            <div className="slider-labels">
              <span style={{fontSize: '0.85rem', color: 'var(--text-muted)'}}>Content</span>
              <input 
                id="detail-alpha-slider" 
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
        )}
        <MovieCarousel 
          title={userId ? "Because you liked this (Hybrid Blend)" : "Because you liked this (Content Similarity)"} 
          movies={recommendations} 
          onMovieSelect={onMovieSelect} 
        />
      </div>
    </div>
  );
}
