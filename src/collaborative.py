import logging
from typing import Tuple, Union, List, Optional
import pandas as pd
from surprise import Dataset, Reader, SVD, Trainset, accuracy, dump
from surprise.model_selection import train_test_split, GridSearchCV
from pathlib import Path

# Configure logging for this module
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def load_surprise_dataset(ratings_path: Union[str, Path] = "data/raw/ratings.csv") -> Dataset:
    """
    Loads ratings data into a scikit-surprise Dataset format.
    
    Args:
        ratings_path (Union[str, Path]): Path to the ratings.csv file.
        
    Returns:
        Dataset: The dataset loaded into scikit-surprise format.
        
    Raises:
        FileNotFoundError: If the ratings file does not exist.
        ValueError: If the required columns are missing in the dataset.
    """
    path = Path(ratings_path)
    if not path.exists():
        logger.error(f"Ratings file not found at: {path.absolute()}")
        raise FileNotFoundError(f"File not found: {path.absolute()}")
        
    try:
        logger.info(f"Loading ratings data from {path}...")
        ratings_df = pd.read_csv(path)
        
        required_cols = {'userId', 'movieId', 'rating'}
        if not required_cols.issubset(ratings_df.columns):
            logger.error(f"Missing required columns. Expected {required_cols}")
            raise ValueError(f"Ratings dataset must contain columns: {required_cols}")
            
        reader = Reader(rating_scale=(0.5, 5.0))
        dataset = Dataset.load_from_df(ratings_df[['userId', 'movieId', 'rating']], reader)
        
        logger.info(f"Successfully loaded {len(ratings_df)} ratings into scikit-surprise format.")
        return dataset
        
    except Exception as e:
        logger.exception("An error occurred while loading the dataset.")
        raise


def split_data(dataset: Dataset, test_size: float = 0.2) -> Tuple[Trainset, list]:
    """
    Splits the scikit-surprise Dataset into train and test sets.
    
    Args:
        dataset (Dataset): The scikit-surprise dataset to split.
        test_size (float): Proportion of the dataset to include in the test split.
        
    Returns:
        Tuple[Trainset, list]: A tuple containing the training set and testing set.
    """
    try:
        logger.info(f"Splitting dataset with test_size={test_size}...")
        trainset, testset = train_test_split(dataset, test_size=test_size)
        logger.info(f"Split complete: {trainset.n_ratings} train ratings, {len(testset)} test ratings.")
        return trainset, testset
    except Exception as e:
        logger.exception("An error occurred while splitting the dataset.")
        raise


def train_svd_model(trainset: Trainset, n_factors: int = 50, n_epochs: int = 30, lr_all: float = 0.005, reg_all: float = 0.04) -> SVD:
    """
    Trains an SVD model on the given trainset.
    
    Args:
        trainset (Trainset): The training data.
        n_factors (int): The number of latent factors.
        n_epochs (int): The number of iterations of the SGD procedure.
        lr_all (float): The learning rate for all parameters.
        reg_all (float): The regularization term for all parameters.
        
    Returns:
        SVD: The trained SVD model.
    """
    try:
        logger.info(f"Initializing SVD model (n_factors={n_factors}, n_epochs={n_epochs}, lr_all={lr_all}, reg_all={reg_all})...")
        model = SVD(n_factors=n_factors, n_epochs=n_epochs, lr_all=lr_all, reg_all=reg_all)
        
        logger.info("Training SVD model...")
        model.fit(trainset)
        logger.info("SVD model training completed successfully.")
        
        return model
    except Exception as e:
        logger.exception("An error occurred while training the SVD model.")
        raise


def tune_svd_model(dataset: Dataset) -> SVD:
    """
    Tunes the hyperparameters of the SVD model using GridSearchCV.
    
    Args:
        dataset (Dataset): The scikit-surprise dataset to tune on.
        
    Returns:
        SVD: The best tuned SVD model.
    """
    try:
        logger.info("Starting hyperparameter tuning for SVD (this may take a minute)...")
        param_grid = {
            'n_factors': [50, 100],
            'n_epochs': [20, 30],
            'lr_all': [0.005, 0.01],
            'reg_all': [0.02, 0.04]
        }
        
        # 3-fold cross validation for speed
        gs = GridSearchCV(SVD, param_grid, measures=['rmse', 'mae'], cv=3, n_jobs=-1)
        gs.fit(dataset)
        
        best_rmse = gs.best_score['rmse']
        best_params = gs.best_params['rmse']
        
        logger.info(f"Tuning complete. Best RMSE: {best_rmse:.4f}")
        logger.info(f"Best parameters: {best_params}")
        
        return gs.best_estimator['rmse']
    except Exception as e:
        logger.exception("An error occurred during hyperparameter tuning.")
        raise


def evaluate_model(model: SVD, testset: list) -> Tuple[float, float]:
    """
    Evaluates the model on the given test set and calculates RMSE and MAE.
    
    Args:
        model (SVD): The trained SVD model.
        testset (list): The testing data.
        
    Returns:
        Tuple[float, float]: A tuple containing the RMSE and MAE scores.
    """
    try:
        logger.info("Evaluating the model on the test set...")
        predictions = model.test(testset)
        
        rmse = accuracy.rmse(predictions, verbose=False)
        mae = accuracy.mae(predictions, verbose=False)
        
        logger.info(f"Model Evaluation -> RMSE: {rmse:.4f}, MAE: {mae:.4f}")
        return rmse, mae
    except Exception as e:
        logger.exception("An error occurred while evaluating the model.")
        raise


def predict_rating(model: SVD, user_id: int, movie_id: int) -> float:
    """
    Predicts the rating a specific user would give to a specific movie.
    
    Args:
        model (SVD): The trained SVD model.
        user_id (int): The ID of the user.
        movie_id (int): The ID of the movie.
        
    Returns:
        float: The predicted rating (estimated).
    """
    try:
        # surprise model.predict takes uid and iid
        prediction = model.predict(uid=user_id, iid=movie_id)
        return float(prediction.est)
    except Exception as e:
        logger.exception(f"An error occurred while predicting rating for user {user_id} and movie {movie_id}.")
        raise


def get_top_n_recommendations(model: SVD, dataset: Dataset, user_id: int, n: int = 10) -> Optional[List[Tuple[int, float]]]:
    """
    Gets the top N movie recommendations for a specific user using the collaborative filtering model.
    
    Args:
        model (SVD): The trained SVD model.
        dataset (Dataset): The scikit-surprise dataset (used to identify unrated movies).
        user_id (int): The ID of the user.
        n (int): The number of recommendations to return.
        
    Returns:
        Optional[List[Tuple[int, float]]]: A list of (movie_id, predicted_rating) tuples, or None if it's a cold-start user.
    """
    try:
        logger.info(f"Generating top {n} recommendations for user {user_id}...")
        
        # We need the full trainset to map raw IDs to inner IDs efficiently
        trainset = dataset.build_full_trainset()
        
        try:
            inner_user_id = trainset.to_inner_uid(user_id)
        except ValueError:
            logger.warning(f"User {user_id} is a cold-start user (not found in dataset). Returning None.")
            return None  # Fallback signal for hybrid engine
            
        # Get inner IDs of movies the user has already rated
        user_rated_items = set([item_id for (item_id, rating) in trainset.ur[inner_user_id]])
        
        # Predict ratings for all movies the user hasn't rated yet
        predictions = []
        for inner_item_id in trainset.all_items():
            if inner_item_id not in user_rated_items:
                raw_item_id = trainset.to_raw_iid(inner_item_id)
                pred = model.predict(user_id, raw_item_id)
                predictions.append((raw_item_id, float(pred.est)))
                
        # Sort by predicted rating (descending)
        predictions.sort(key=lambda x: x[1], reverse=True)
        
        return predictions[:n]
        
    except Exception as e:
        logger.exception(f"An error occurred while getting top recommendations for user {user_id}.")
        raise


def save_model(model: SVD, filepath: Union[str, Path] = "artifacts/svd_model.pkl"):
    """
    Saves the trained SVD model to disk.
    
    Args:
        model (SVD): The trained model to save.
        filepath (Union[str, Path]): The destination file path.
    """
    try:
        path = Path(filepath)
        # Ensure the parent directory exists
        path.parent.mkdir(parents=True, exist_ok=True)
        
        logger.info(f"Saving SVD model to {path}...")
        # surprise.dump takes a file name, optionally saves predictions, and an algorithm
        dump.dump(str(path), algo=model)
        logger.info("Model successfully saved.")
        
    except Exception as e:
        logger.exception("An error occurred while saving the model.")
        raise


if __name__ == "__main__":
    # Example execution for testing purposes
    try:
        # Resolve path relative to script execution
        test_path = Path("data/raw/ratings.csv")
        if not test_path.exists():
            test_path = Path("../data/raw/ratings.csv")
            
        data = load_surprise_dataset(test_path)
        
        # Testing training and evaluation with best parameters
        trainset, testset = split_data(data, test_size=0.2)
        svd_model = train_svd_model(trainset)
        
        # Test evaluation
        rmse, mae = evaluate_model(svd_model, testset)
        
        # Test prediction
        sample_user = 1
        sample_movie = 1
        pred = predict_rating(svd_model, sample_user, sample_movie)
        logger.info(f"Predicted rating for User {sample_user} on Movie {sample_movie}: {pred:.2f}")
        
        # Test top N recommendations
        top_n = get_top_n_recommendations(svd_model, data, user_id=1, n=5)
        logger.info(f"Top 5 recommendations for User 1: {top_n}")
        
        # Test cold-start handling
        cold_start_recs = get_top_n_recommendations(svd_model, data, user_id=999999, n=5)
        logger.info(f"Cold-start test for User 999999: {cold_start_recs}")
        
        # Test model saving
        save_path = Path("artifacts/svd_model.pkl")
        if not save_path.parent.exists():
            save_path = Path("../artifacts/svd_model.pkl")
        save_model(svd_model, filepath=save_path)
        
    except Exception as e:
        logger.error(f"Module execution failed: {e}")
