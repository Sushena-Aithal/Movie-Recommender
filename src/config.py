from pathlib import Path

# ==========================================
# 1. DIRECTORY SETUP
# ==========================================
# This dynamically finds the root 'MOVIE-RECOMMENDER' folder 
# no matter whose computer the code is running on.
# (__file__ is config.py, parent is src/, parent.parent is the root)
BASE_DIR = Path(__file__).resolve().parent.parent

# Define the main operational directories
DATA_DIR = BASE_DIR / "data"
ARTIFACTS_DIR = BASE_DIR / "artifacts"
MODELS_DIR = BASE_DIR / "models"


# ==========================================
# 2. ARTIFACT PATHS
# ==========================================
# Paths to your saved machine learning models and matrices
SVD_MODEL_PATH = ARTIFACTS_DIR / "svd_model.pkl"
TFIDF_VECTORIZER_PATH = ARTIFACTS_DIR / "tfidf_vectorizer.pkl"
COSINE_SIM_PATH = ARTIFACTS_DIR / "cosine_sim.pkl"


# ==========================================
# 3. DATA PATHS
# ==========================================
# Example paths for reading/writing datasets
RAW_DATA_PATH = DATA_DIR / "raw_movies.csv"
PROCESSED_DATA_PATH = DATA_DIR / "processed_movies.csv"


# ==========================================
# 4. MODEL HYPERPARAMETERS
# ==========================================
# Default weight for the Hybrid Recommendation Engine
# Score = (ALPHA * CF_score) + ((1-ALPHA) * Content_score)
DEFAULT_HYBRID_ALPHA = 0.5