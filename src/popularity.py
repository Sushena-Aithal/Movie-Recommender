import pandas as pd
import logging
from typing import List

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

class PopularityRecommender:
    """
    A non-personalized recommender that ranks movies by global popularity.
    Acts as a baseline for comparing the advanced Hybrid/CF models.
    """
    def __init__(self, min_ratings_percentile: float = 0.90):
        self.min_ratings_percentile = min_ratings_percentile
        self.popular_movies = pd.DataFrame()
        
    def fit(self, ratings_path: str, movies_path: str):
        """
        Calculates IMDB-style weighted ratings to find globally popular movies.
        """
        try:
            logger.info("Loading ratings and movies for Popularity Baseline...")
            ratings = pd.read_csv(ratings_path)
            movies = pd.read_csv(movies_path)
            
            # Calculate vote counts and vote averages
            vote_counts = ratings.groupby('movieId')['rating'].count().reset_index()
            vote_counts.columns = ['movieId', 'vote_count']
            
            vote_averages = ratings.groupby('movieId')['rating'].mean().reset_index()
            vote_averages.columns = ['movieId', 'vote_average']
            
            # Merge
            df = movies.merge(vote_counts, on='movieId', how='inner').merge(vote_averages, on='movieId', how='inner')
            
            # IMDB Formula variables
            C = df['vote_average'].mean()
            m = df['vote_count'].quantile(self.min_ratings_percentile)
            
            # Filter out movies with too few votes
            q_movies = df.copy().loc[df['vote_count'] >= m]
            
            def weighted_rating(x, m=m, C=C):
                v = x['vote_count']
                R = x['vote_average']
                return (v / (v + m) * R) + (m / (m + v) * C)
                
            logger.info(f"Applying weighted IMDB formula (m={m:.1f}, C={C:.2f})...")
            q_movies['score'] = q_movies.apply(weighted_rating, axis=1)
            
            # Sort descending
            self.popular_movies = q_movies.sort_values('score', ascending=False)
            logger.info("Popularity model successfully trained!")
            
        except Exception as e:
            logger.exception("Error fitting Popularity recommender.")
            raise
            
    def recommend(self, n: int = 10) -> List[str]:
        """
        Returns the top n most popular movies globally.
        """
        if self.popular_movies.empty:
            logger.warning("Model not fitted. Call fit() first.")
            return []
            
        return self.popular_movies['title'].head(n).tolist()

if __name__ == "__main__":
    pop_engine = PopularityRecommender()
    # By default, use a high percentile so we only look at movies with lots of ratings
    pop_engine.fit('data/raw/ratings.csv', 'data/raw/movies.csv')
    
    print("\nTop 10 Most Popular Movies (Baseline):")
    recs = pop_engine.recommend(10)
    for i, title in enumerate(recs, 1):
        print(f"{i}. {title}")
