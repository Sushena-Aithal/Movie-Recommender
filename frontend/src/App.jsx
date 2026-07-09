import React, { useState } from 'react';
import SearchBar from './components/SearchBar';
import UserLogin from './components/UserLogin';
import RecommendedGrid from './components/RecommendedGrid';
import MovieDetailView from './components/MovieDetailView';
import UserDirectory from './components/UserDirectory';
import './App.css';

function App() {
  const [currentUserId, setCurrentUserId] = useState(null);
  const [selectedMovieId, setSelectedMovieId] = useState(null);
  const [showDropdown, setShowDropdown] = useState(false);
  const [view, setView] = useState('home');

  const handleLogin = (id) => {
    setCurrentUserId(id);
  };

  const handleLogout = () => {
    setCurrentUserId(null);
    setShowDropdown(false);
  };

  const handleMovieSelect = (movieOrId) => {
    // Component might pass the whole movie object or just the ID. Ensure we grab the ID.
    const id = typeof movieOrId === 'object' ? movieOrId.movieId : movieOrId;
    setSelectedMovieId(id);
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  const handleBackToHome = () => {
    setSelectedMovieId(null);
    setView('home');
  };

  return (
    <div className="app-container">
      <header className="app-header glass">
        <div className="header-logo" onClick={handleBackToHome}>
          🎬 <span className="gradient-text">MovieMatrix</span>
        </div>
        <div className="header-search">
          <SearchBar onMovieSelect={handleMovieSelect} />
        </div>
        <div className="header-nav">
          <button className="nav-btn glass" onClick={() => { setView('directory'); setSelectedMovieId(null); }}>User Directory</button>
        </div>
        {currentUserId && (
          <div className="header-profile" onClick={() => setShowDropdown(!showDropdown)}>
            <div className="profile-icon">👤</div>
            {showDropdown && (
              <div className="profile-dropdown glass fade-in">
                <div className="dropdown-item" onClick={handleLogout}>
                  Logout
                </div>
              </div>
            )}
          </div>
        )}
      </header>

      <main className="app-main">
        {selectedMovieId ? (
          <MovieDetailView 
            movieId={selectedMovieId} 
            userId={currentUserId}
            onMovieSelect={handleMovieSelect} 
            onBack={handleBackToHome} 
          />
        ) : view === 'directory' ? (
          <UserDirectory onUserSelect={(id) => { handleLogin(id); setView('home'); }} />
        ) : (
          <div className="home-view fade-in">
            <div className="hero-section">
              <h1 className="hero-title">Discover Your Next Favorite Film</h1>
              <p className="hero-subtitle">Our Hybrid AI blends your personal viewing history with mathematical semantic metadata to find your perfect movie.</p>
            </div>
            
            {!currentUserId && (
              <UserLogin currentUserId={currentUserId} onLogin={handleLogin} />
            )}
            
            <RecommendedGrid userId={currentUserId} onMovieSelect={handleMovieSelect} />
          </div>
        )}
      </main>
    </div>
  );
}

export default App;
