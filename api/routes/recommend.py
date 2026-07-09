from fastapi import APIRouter, HTTPException, Query, Request, Path
from api.schemas import RecommendationResponse
import pandas as pd
import logging

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/recommend",
    tags=["Recommendations"]
)

def _get_genres(raw_movies_df: pd.DataFrame, movie_id: int):
    if raw_movies_df is not None and not raw_movies_df.empty:
        match = raw_movies_df[raw_movies_df['movieId'] == movie_id]
        if not match.empty:
            g = match.iloc[0]['genres']
            return str(g).split('|') if pd.notna(g) else []
    return []

@router.get("/content/{movie_id}", response_model=RecommendationResponse)
async def get_content_recommendations(
    request: Request,
    movie_id: int = Path(..., gt=0, description="The target movie ID"), 
    n: int = Query(10, gt=0, le=50, description="Number of recommendations to return")
):
    """
    Returns pure Content-Based recommendations for a given movie based strictly on semantic metadata.
    """
    content_engine = request.app.state.content_engine
    movies_df = request.app.state.movies_df
    raw_movies_df = request.app.state.raw_movies_df
    
    if content_engine is None or movies_df is None or movies_df.empty:
        raise HTTPException(status_code=500, detail="Recommendation engine is currently unavailable.")
        
    # Verify the movie exists
    if movies_df[movies_df['movieId'] == movie_id].empty:
        raise HTTPException(status_code=404, detail=f"Movie with ID {movie_id} not found.")
        
    try:
        # Since alpha=0.0, the user_id doesn't matter (CF is ignored). We pass a dummy user_id=0.
        recs = content_engine.recommend(user_id=0, movie_id=movie_id, n=n)
        
        # Format the output
        results = []
        for rec_id, score in recs:
            row = movies_df[movies_df['movieId'] == rec_id].iloc[0]
            results.append({
                "movieId": int(row['movieId']),
                "title": str(row['title']),
                "genres": _get_genres(raw_movies_df, int(row['movieId'])),
                "similarity_score": round(float(score), 4)
            })
            
        return {
            "target_movie_id": movie_id, 
            "algorithm": "content_based",
            "recommendations": results
        }
        
    except Exception as e:
        logger.exception("Error generating content recommendations.")
        raise HTTPException(status_code=500, detail="Internal error generating recommendations.")

@router.get("/user/{user_id}", response_model=RecommendationResponse)
async def get_hybrid_recommendations(
    request: Request,
    user_id: int = Path(..., gt=0, description="The user ID requesting recommendations"), 
    movie_id: int = Query(None, gt=0, description="Optional current movie context to blend with user history"),
    n: int = Query(10, gt=0, le=50, description="Number of recommendations to return"),
    alpha: float = Query(0.6, ge=0.0, le=1.0, description="Blend ratio (0.0 = content only, 1.0 = CF only)")
):
    """
    Returns personalized Hybrid recommendations.
    Blends CF-predicted user history with Content similarity if `movie_id` is provided.
    If no `movie_id` is provided, it relies on pure Collaborative Filtering personalization.
    """
    hybrid_engine = request.app.state.hybrid_engine
    movies_df = request.app.state.movies_df
    raw_movies_df = request.app.state.raw_movies_df
    
    if hybrid_engine is None or movies_df is None or movies_df.empty:
        raise HTTPException(status_code=500, detail="Recommendation engine is currently unavailable.")
        
    if movie_id is not None and movies_df[movies_df['movieId'] == movie_id].empty:
        raise HTTPException(status_code=404, detail=f"Contextual Movie with ID {movie_id} not found.")
        
    try:
        # If the user wants content blend (alpha < 1.0) but didn't provide a movie, find their favorite
        actual_movie_id = movie_id
        if actual_movie_id is None and alpha < 1.0:
            ratings_df = getattr(request.app.state, 'ratings_df', None)
            if ratings_df is not None and not ratings_df.empty:
                user_ratings = ratings_df[ratings_df['userId'] == user_id]
                if not user_ratings.empty:
                    best_movie = user_ratings.sort_values(by=['rating', 'timestamp'], ascending=[False, False]).iloc[0]
                    actual_movie_id = int(best_movie['movieId'])
                    logger.info(f"Auto-selected context movie {actual_movie_id} for user {user_id}")
                    
        recs = hybrid_engine.recommend(user_id=user_id, movie_id=actual_movie_id, n=n, alpha=alpha)
        
        # Format the output
        results = []
        for rec_id, score in recs:
            row = movies_df[movies_df['movieId'] == rec_id].iloc[0]
            results.append({
                "movieId": int(row['movieId']),
                "title": str(row['title']),
                "genres": _get_genres(raw_movies_df, int(row['movieId'])),
                "hybrid_score": round(float(score), 4)
            })
            
        return {
            "user_id": user_id, 
            "context_movie_id": actual_movie_id,
            "algorithm": "hybrid" if actual_movie_id else "collaborative_filtering",
            "recommendations": results
        }
        
    except Exception as e:
        logger.exception(f"Error generating hybrid recommendations for user {user_id}.")
        raise HTTPException(status_code=500, detail="Internal error generating recommendations.")
