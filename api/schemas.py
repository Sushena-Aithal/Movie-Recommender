from pydantic import BaseModel, Field
from typing import List, Optional

class MovieBase(BaseModel):
    movieId: int = Field(..., description="The unique identifier for the movie")
    title: str = Field(..., description="The full title of the movie")
    genres: List[str] = Field(default_factory=list, description="List of genres associated with the movie")

class MovieDetail(MovieBase):
    tmdbId: Optional[int] = Field(None, description="The TMDB identifier used for fetching external data")
    poster_url: str = Field(..., description="A valid URL pointing to the movie's poster image")

class MovieSearchResponse(BaseModel):
    results: List[MovieBase]

class RecommendationItem(MovieBase):
    similarity_score: Optional[float] = Field(None, description="The pure content-based similarity score")
    hybrid_score: Optional[float] = Field(None, description="The mathematically blended hybrid recommendation score")

class RecommendationResponse(BaseModel):
    user_id: Optional[int] = Field(None, description="The user for whom recommendations were generated")
    target_movie_id: Optional[int] = Field(None, description="The target movie used for content similarity")
    context_movie_id: Optional[int] = Field(None, description="The context movie used for hybrid blending")
    algorithm: str = Field(..., description="The algorithm used to generate the recommendations")
    recommendations: List[RecommendationItem] = Field(..., description="The list of recommended movies")
