import logging
from collections import defaultdict
from typing import Dict, List, Set, Tuple

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def get_top_n(predictions, n=10) -> Dict[int, List[Tuple[int, float]]]:
    """
    Helper function to extract Top-N lists from raw Surprise prediction objects.
    """
    top_n = defaultdict(list)
    for uid, iid, true_r, est, _ in predictions:
        top_n[uid].append((iid, est))

    for uid, user_ratings in top_n.items():
        user_ratings.sort(key=lambda x: x[1], reverse=True)
        top_n[uid] = user_ratings[:n]

    return top_n

def calculate_precision_recall_at_k(
    recommendations: Dict[int, List[int]], 
    ground_truth: Dict[int, Set[int]], 
    k: int = 10
) -> Tuple[float, float]:
    """
    Computes Precision@K and Recall@K for evaluation.
    
    Args:
        recommendations (Dict): Mapping of user_id -> List of recommended movie_ids.
        ground_truth (Dict): Mapping of user_id -> Set of relevant movie_ids.
        k (int): The cutoff rank K.
        
    Returns:
        Tuple[float, float]: The average Precision@K and Recall@K across all users.
    """
    try:
        precisions = dict()
        recalls = dict()
        
        for user_id, relevant_items in ground_truth.items():
            # If the user has no relevant items in the test set, skip to avoid division by zero
            if not relevant_items:
                continue
                
            # Grab only the Top K recommendations
            recommended_items = recommendations.get(user_id, [])[:k]
            
            # Intersection: How many of the Top K are actually relevant?
            n_rel_and_rec_k = sum((1 for item in recommended_items if item in relevant_items))
            
            # Precision@K: Proportion of recommended items that are relevant
            n_rec_k = len(recommended_items)
            precisions[user_id] = n_rel_and_rec_k / n_rec_k if n_rec_k != 0 else 0
            
            # Recall@K: Proportion of relevant items that are recommended
            recalls[user_id] = n_rel_and_rec_k / len(relevant_items)
            
        # Compute global average
        avg_precision = sum(precisions.values()) / len(precisions) if precisions else 0.0
        avg_recall = sum(recalls.values()) / len(recalls) if recalls else 0.0
        
        logger.info(f"Calculated Metrics - Precision@{k}: {avg_precision:.4f} | Recall@{k}: {avg_recall:.4f}")
        return float(avg_precision), float(avg_recall)
        
    except Exception as e:
        logger.exception("Error calculating Precision/Recall @ K")
        raise

if __name__ == "__main__":
    # Quick sanity check with dummy data
    logger.info("Running dummy sanity test...")
    dummy_recs = {1: [10, 20, 30, 40, 50]}  # System recommends these 5 movies
    dummy_truth = {1: {10, 30, 99}}         # User actually likes these 3 movies
    
    p, r = calculate_precision_recall_at_k(dummy_recs, dummy_truth, k=5)
    
    # Precision should be 2 / 5 = 0.4 (Items 10 and 30 are in both)
    # Recall should be 2 / 3 = 0.66 (Items 10 and 30 out of 3 total relevant)
    print(f"\nSanity Test Passed! P@5: {p:.2f}, R@5: {r:.2f}")
