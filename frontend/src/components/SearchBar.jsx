import React, { useState, useEffect, useRef } from 'react';
import './SearchBar.css';

export default function SearchBar({ onMovieSelect }) {
  const [query, setQuery] = useState('');
  const [results, setResults] = useState([]);
  const [isOpen, setIsOpen] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const wrapperRef = useRef(null);

  // Close dropdown if user clicks completely outside the search component
  useEffect(() => {
    function handleClickOutside(event) {
      if (wrapperRef.current && !wrapperRef.current.contains(event.target)) {
        setIsOpen(false);
      }
    }
    document.addEventListener("mousedown", handleClickOutside);
    return () => document.removeEventListener("mousedown", handleClickOutside);
  }, [wrapperRef]);

  // Debounced API call to our FastAPI backend
  useEffect(() => {
    if (!query || query.trim().length === 0) {
      setResults([]);
      setIsOpen(false);
      return;
    }

    const delayDebounceFn = setTimeout(async () => {
      setLoading(true);
      setError(null);
      try {
        const response = await fetch(`${import.meta.env.VITE_API_BASE_URL}/movies/search?q=${encodeURIComponent(query)}`);
        if (!response.ok) throw new Error("API Error");
        const data = await response.json();
        setResults(data.results || []);
        setIsOpen(true);
      } catch (error) {
        console.error("Error fetching search results:", error);
        setError("Search currently unavailable");
        setIsOpen(true);
      } finally {
        setLoading(false);
      }
    }, 300);

    return () => clearTimeout(delayDebounceFn);
  }, [query]);

  const handleSelect = (movie) => {
    setQuery('');
    setIsOpen(false);
    if (onMovieSelect) onMovieSelect(movie);
  };

  return (
    <div className="search-bar-wrapper" ref={wrapperRef}>
      <div className="search-input-container">
        <input 
          type="text" 
          className="search-input glass" 
          placeholder="Search for any movie..." 
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          onFocus={() => { if (results.length > 0) setIsOpen(true); }}
        />
        {loading && <div className="search-spinner"></div>}
      </div>

      {isOpen && (query.trim().length > 0) && (
        <div className="search-dropdown glass">
          {error && (
            <div className="search-result-item" style={{ color: '#fca5a5' }}>
              ⚠️ {error}
            </div>
          )}
          {!error && !loading && results.length === 0 && (
            <div className="search-result-item" style={{ color: 'var(--text-muted)' }}>
              No movies found matching "{query}"
            </div>
          )}
          {!error && results.map((movie) => (
            <div 
              key={movie.movieId} 
              className="search-result-item"
              onClick={() => handleSelect(movie)}
            >
              <div className="search-result-title">{movie.title}</div>
              <div className="search-result-genres">
                {movie.genres && movie.genres.join(' • ')}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
