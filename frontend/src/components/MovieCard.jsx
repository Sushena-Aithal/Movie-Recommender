import React from 'react';
import './MovieCard.css';

export default function MovieCard({ movie, onClick }) {
  // If no poster provided, fallback to a placeholder
  const posterUrl = movie.poster_url || `https://via.placeholder.com/300x450/1e293b/ffffff?text=${encodeURIComponent(movie.title)}`;
  
  // Choose the score to display based on what the API returned
  const score = movie.hybrid_score || movie.similarity_score;
  const scorePercentage = score ? (score * 100).toFixed(0) : null;
  
  return (
    <div className="movie-card glass" onClick={() => onClick && onClick(movie.movieId)}>
      <div className="movie-card-image-wrapper">
        <img src={posterUrl} alt={movie.title} className="movie-card-image" loading="lazy" />
        {scorePercentage && (
          <div className="movie-card-badge">
            {scorePercentage}% Match
          </div>
        )}
      </div>
      <div className="movie-card-content">
        <h3 className="movie-card-title">{movie.title}</h3>
        <div className="movie-card-genres">
          {movie.genres && movie.genres.slice(0, 3).map((genre, idx) => (
            <span key={idx} className="genre-tag">{genre}</span>
          ))}
        </div>
      </div>
    </div>
  );
}
