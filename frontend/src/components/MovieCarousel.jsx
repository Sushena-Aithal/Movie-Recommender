import React, { useRef } from 'react';
import MovieCard from './MovieCard';
import './MovieCarousel.css';

export default function MovieCarousel({ title, movies, onMovieSelect }) {
  const scrollRef = useRef(null);

  const scroll = (offset) => {
    if (scrollRef.current) {
      scrollRef.current.scrollLeft += offset;
    }
  };

  if (!movies || movies.length === 0) return null;

  return (
    <div className="carousel-container">
      <h2 className="carousel-title">{title}</h2>
      <div className="carousel-wrapper">
        <button className="carousel-btn left" onClick={() => scroll(-400)}>&#8249;</button>
        <div className="carousel-track" ref={scrollRef}>
          {movies.map((movie, index) => (
            <MovieCard key={`${movie.movieId}-${index}`} movie={movie} onClick={onMovieSelect} />
          ))}
        </div>
        <button className="carousel-btn right" onClick={() => scroll(400)}>&#8250;</button>
      </div>
    </div>
  );
}
