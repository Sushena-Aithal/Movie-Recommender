import logging
from typing import List, Tuple, Dict, Any, Optional
import pandas as pd
from pathlib import Path

# Configure logging for this module
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class HybridRecommender:
    """
    Hybrid Recommender System combining Content-Based and Collaborative Filtering models.
    """
    def __init__(self, alpha: float = 0.6):
        """
        Initializes the Hybrid Recommender using a weighted alpha parameter.
        hybrid_score = alpha * CF + (1 - alpha) * content
        
        Args:
            alpha (float): The weight (0.0 to 1.0) given to the collaborative filtering score. 
                           The content score weight will be (1 - alpha).
        """
        logger.info(f"Initializing Hybrid Recommender with alpha={alpha}...")
        if not (0.0 <= alpha <= 1.0):
            raise ValueError("Alpha must be between 0.0 and 1.0.")
            
        self.alpha = alpha
        self.cf_weight = alpha
        self.content_weight = 1.0 - alpha
        
        # Placeholders for loaded models
        self.cf_model = None
        self.content_sim_matrix = None

    @staticmethod
    def normalize_scores(scores: List[float]) -> List[float]:
        """
        Normalizes a list of scores to a [0, 1] scale using Min-Max scaling.
        Useful when you want to scale a batch of predictions relative to each other.
        
        Args:
            scores (List[float]): A list of raw scores.
            
        Returns:
            List[float]: The normalized scores on a 0-1 scale.
        """
        if not scores:
            return []
            
        min_score = min(scores)
        max_score = max(scores)
        
        if min_score == max_score:
            return [1.0 for _ in scores]
            
        return [(s - min_score) / (max_score - min_score) for s in scores]

    def compute_hybrid_score(self, cf_prediction: Optional[float], content_similarity: Optional[float], popularity_score: float = 0.0, max_rating: float = 5.0, alpha: Optional[float] = None) -> float:
        """
        Computes the final hybrid score by combining CF and Content-based scores.
        If cf_prediction is None (cold-start user), falls back to content-based only (alpha=0).
        If content_similarity is None (missing metadata), falls back to CF only.
        If both are None (new movie), falls back to a normalized popularity score.
        CF predictions are normalized to a [0, 1] scale to match content similarity.
        
        Args:
            cf_prediction (Optional[float]): The predicted rating from the CF model (e.g., 0.5 to 5.0), or None for cold-start.
            content_similarity (Optional[float]): The cosine similarity score from the Content model (0.0 to 1.0), or None.
            popularity_score (float): Normalized popularity score [0, 1] used as a fallback for brand new movies.
            max_rating (float): The maximum possible rating to normalize the CF score.
            
        Returns:
            float: The combined hybrid score (0.0 to 1.0).
        """
        try:
            # Completely cold-start movie (no CF history and no content similarity)
            if cf_prediction is None and content_similarity is None:
                return float(min(max(popularity_score, 0.0), 1.0))
                
            # Content missing (e.g., no metadata for movie) -> rely entirely on CF prediction
            if content_similarity is None:
                return float(min(max(cf_prediction / max_rating, 0.0), 1.0))
                
            # Ensure content similarity is bounded [0, 1]
            content_sim_bounded = min(max(content_similarity, 0.0), 1.0)
            
            # Cold-start fallback: If no CF prediction, use purely content (alpha = 0)
            if cf_prediction is None:
                return float(content_sim_bounded)
                
            # Standard case: Hybrid calculation
            cf_normalized = min(max(cf_prediction / max_rating, 0.0), 1.0)
            current_alpha = alpha if alpha is not None else self.alpha
            current_content_weight = 1.0 - current_alpha
            hybrid_score = (current_alpha * cf_normalized) + (current_content_weight * content_sim_bounded)
            
            return float(hybrid_score)
        except Exception as e:
            logger.exception("Error computing hybrid score.")
            raise

    def recommend(self, user_id: int, movie_id: Optional[int] = None, n: int = 10, alpha: Optional[float] = None) -> List[Tuple[int, float]]:
        """
        Generates a hybrid ranked list of movie recommendations for a user.
        
        Args:
            user_id (int): The ID of the user.
            movie_id (Optional[int]): A specific movie ID to base content similarity on. 
                                      If None, relies primarily on CF or falls back to popularity.
            n (int): The number of recommendations to return.
            
        Returns:
            List[Tuple[int, float]]: A list of tuples containing (movie_id, hybrid_score), sorted descending.
        """
        try:
            logger.info(f"Generating top {n} hybrid recommendations for User {user_id} (Target Movie: {movie_id})...")
            
            # Ensure models are loaded (we'll implement load_models in a future task)
            if self.cf_model is None or self.content_sim_matrix is None or not hasattr(self, 'movies_df'):
                logger.warning("Models not loaded! Returning empty list.")
                return []
                
            # Get index of the target movie for content similarity
            target_idx = None
            if movie_id is not None:
                matches = self.movies_df[self.movies_df['movieId'] == movie_id]
                if not matches.empty:
                    target_idx = matches.index[0]
                else:
                    logger.warning(f"Movie ID {movie_id} not found in database. Content similarity will be ignored.")
            
            hybrid_scores = []
            
            # Iterate through all movies to score them
            for idx, row in self.movies_df.iterrows():
                current_movie_id = row['movieId']
                
                # 1. Get CF Prediction
                cf_pred = None
                try:
                    # model.predict gives us a prediction. If user/item is completely unknown,
                    # details['was_impossible'] is often set to True.
                    pred = self.cf_model.predict(user_id, current_movie_id)
                    if not pred.details.get('was_impossible', False):
                        cf_pred = float(pred.est)
                except Exception:
                    pass
                    
                # 2. Get Content Similarity
                content_sim = None
                if target_idx is not None:
                    content_sim = float(self.content_sim_matrix[target_idx][idx])
                    
                # 3. Get Popularity (Placeholder for now, can be updated later)
                popularity = 0.5 
                
                # 4. Compute Hybrid Score
                score = self.compute_hybrid_score(cf_pred, content_sim, popularity_score=popularity, alpha=alpha)
                hybrid_scores.append((current_movie_id, score))
                
            # Sort by score descending
            hybrid_scores.sort(key=lambda x: x[1], reverse=True)
            
            # Remove the target movie itself from recommendations if applicable
            if movie_id is not None:
                hybrid_scores = [item for item in hybrid_scores if item[0] != movie_id]
                
            return hybrid_scores[:n]
            
        except Exception as e:
            logger.exception("Error generating hybrid recommendations.")
            raise

if __name__ == "__main__":
    # Test script for the hybrid engine
    logger.info("Hybrid recommender module ready.")
    
    # Test the scoring function
    hybrid_engine = HybridRecommender(alpha=0.7)
    
    sample_cf_rating = 4.5  # Out of 5.0 (Normalized = 0.9)
    sample_content_sim = 0.8 # Out of 1.0
    
    score = hybrid_engine.compute_hybrid_score(sample_cf_rating, sample_content_sim)
    # Expected: (0.7 * 0.9) + (0.3 * 0.8) = 0.63 + 0.24 = 0.87
    logger.info(f"Test Hybrid Score (Standard User): {score:.4f}")
    
    # Test cold-start (alpha effectively 0)
    cold_score = hybrid_engine.compute_hybrid_score(None, sample_content_sim)
    # Expected: 0.8
    logger.info(f"Test Hybrid Score (Cold-Start User): {cold_score:.4f}")
    
    # Test new movie fallback (popularity)
    new_movie_score = hybrid_engine.compute_hybrid_score(None, None, popularity_score=0.65)
    # Expected: 0.65
    logger.info(f"Test Hybrid Score (New Movie Fallback): {new_movie_score:.4f}")
    
    # Test min-max normalization
    sample_scores = [3.5, 4.0, 5.0]
    normalized = HybridRecommender.normalize_scores(sample_scores)
    logger.info(f"Min-Max Normalized Scores {sample_scores} -> {normalized}")
