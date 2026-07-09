from fastapi import APIRouter, HTTPException, Query, Request, Path
from api.schemas import MovieSearchResponse, MovieDetail
import pandas as pd
import logging

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/movies",
    tags=["Movies"]
)

@router.get("/search", response_model=MovieSearchResponse)
async def search_movies(request: Request, q: str = Query(..., description="The search query for autocomplete")):
    """
    Search for movies by title to power a frontend autocomplete feature.
    """
    movies_df = request.app.state.movies_df
    raw_movies_df = request.app.state.raw_movies_df
    
    if movies_df is None or movies_df.empty:
        raise HTTPException(status_code=500, detail="Movies database is currently unavailable.")
        
    if not q or len(q.strip()) == 0:
        return {"results": []}
        
    search_query = q.strip().lower()
    
    matches = movies_df[movies_df['title_lower'].str.contains(search_query, na=False)]
    top_matches = matches.head(15)
    
    results = []
    for _, row in top_matches.iterrows():
        movie_id = int(row['movieId'])
        
        # Get genres from raw_movies_df
        genres = []
        if raw_movies_df is not None and not raw_movies_df.empty:
            raw_match = raw_movies_df[raw_movies_df['movieId'] == movie_id]
            if not raw_match.empty:
                g = raw_match.iloc[0]['genres']
                genres = str(g).split('|') if pd.notna(g) else []
                
        results.append({
            "movieId": movie_id,
            "title": str(row['title']),
            "genres": genres
        })
        
    return {"results": results}

@router.get("/{movie_id}", response_model=MovieDetail)
async def get_movie(request: Request, movie_id: int = Path(..., gt=0, description="The unique movie ID")):
    """
    Retrieve a specific movie's metadata and poster identifier.
    """
    movies_df = request.app.state.movies_df
    links_df = request.app.state.links_df
    raw_movies_df = request.app.state.raw_movies_df
    
    if movies_df is None or movies_df.empty:
        raise HTTPException(status_code=500, detail="Movies database is currently unavailable.")
        
    movie_match = movies_df[movies_df['movieId'] == movie_id]
    if movie_match.empty:
        raise HTTPException(status_code=404, detail="Movie not found.")
        
    row = movie_match.iloc[0]
    
    # Get TMDB ID for poster fetching
    tmdb_id = None
    if links_df is not None and not links_df.empty:
        link_match = links_df[links_df['movieId'] == movie_id]
        if not link_match.empty and pd.notna(link_match.iloc[0]['tmdbId']):
            tmdb_id = int(link_match.iloc[0]['tmdbId'])
            
    # Get genres from raw_movies_df
    genres = []
    if raw_movies_df is not None and not raw_movies_df.empty:
        raw_match = raw_movies_df[raw_movies_df['movieId'] == movie_id]
        if not raw_match.empty:
            g = raw_match.iloc[0]['genres']
            genres = str(g).split('|') if pd.notna(g) else []
            
    # Provide a placeholder poster URL
    poster_url = f"https://via.placeholder.com/300x450?text={str(row['title']).replace(' ', '+')}"
        
    return {
        "movieId": int(row['movieId']),
        "title": str(row['title']),
        "genres": genres,
        "tmdbId": tmdb_id,
        "poster_url": poster_url
    }
