from fastapi import APIRouter, Request, HTTPException
import pandas as pd
import logging

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/users",
    tags=["Users"]
)

@router.get("/genres")
def get_user_genres(request: Request):
    """
    Returns a list of all users and their top 3 favorite genres based on their ratings.
    """
    try:
        ratings = pd.read_csv("data/raw/ratings.csv")
        movies = request.app.state.raw_movies_df
        
        if movies is None or movies.empty:
            raise HTTPException(status_code=500, detail="Movie data unavailable")
            
        # Merge ratings with movies to get genres
        df = ratings.merge(movies[['movieId', 'genres']], on='movieId')
        
        # Filter for high ratings to find "favorites"
        df = df[df['rating'] >= 4.0]
        
        # Split genres and explode so each row has one genre
        df['genre'] = df['genres'].str.split('|')
        df = df.explode('genre')
        
        # Filter out "no genres listed" if it exists
        df = df[df['genre'] != '(no genres listed)']
        
        # Count genres per user
        genre_counts = df.groupby(['userId', 'genre']).size().reset_index(name='count')
        
        # Sort and get top 3 for each user
        genre_counts = genre_counts.sort_values(['userId', 'count'], ascending=[True, False])
        top_genres = genre_counts.groupby('userId').head(3)
        
        # Aggregate to list of dicts
        user_profiles = []
        for user_id, group in top_genres.groupby('userId'):
            user_profiles.append({
                "userId": int(user_id),
                "topGenres": group['genre'].tolist()
            })
            
        return {"users": user_profiles}
        
    except Exception as e:
        logger.exception("Error generating user genres directory")
        raise HTTPException(status_code=500, detail="Internal error generating user directory")
