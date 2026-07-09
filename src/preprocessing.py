import pandas as pd
import logging

# Set up basic logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s')

def clean_movie_metadata(movies_df: pd.DataFrame) -> pd.DataFrame:
    """
    Cleans the movies dataframe: extracts the release year,
    cleans the title, formats genres into lists and strings,
    and removes duplicate movie entries.
    """
    df = movies_df.copy()
    
    # Drop absolute duplicates based on movieId
    df = df.drop_duplicates(subset=['movieId'], keep='first')
    
    # Extract the year
    df['year'] = df['title'].str.extract(r'\((\d{4})\)', expand=False)
    df['title'] = df['title'].str.replace(r'\s*\(\d{4}\)', '', regex=True).str.strip()
    df['year'] = df['year'].fillna('Unknown')
    
    # Handle duplicate/inconsistent movie entries (same title and year)
    df = df.drop_duplicates(subset=['title', 'year'], keep='first')
    
    # Split pipe-separated genres into a list
    df['genres_list'] = df['genres'].str.split('|')
    
    # Create a space-separated version specifically for the ML Vectorizer
    df['genres_string'] = df['genres'].str.replace('|', ' ', regex=False).replace('(no genres listed)', '')
    
    # Drop the original messy column
    df = df.drop(columns=['genres'])
    
    return df

def filter_ratings(ratings_df: pd.DataFrame, min_movie_ratings: int = 5) -> pd.DataFrame:
    """
    Removes movies from the ratings dataset that have fewer than the specified 
    number of ratings to reduce matrix sparsity. Also handles duplicate user-movie ratings.
    """
    logging.info(f"Original ratings count: {len(ratings_df)}")
    
    # Handle duplicate/inconsistent rating entries (same user rating the same movie multiple times)
    # Keep the most recent rating if a timestamp exists, otherwise keep the last one found
    if 'timestamp' in ratings_df.columns:
        ratings_clean = ratings_df.sort_values('timestamp').drop_duplicates(subset=['userId', 'movieId'], keep='last')
    else:
        ratings_clean = ratings_df.drop_duplicates(subset=['userId', 'movieId'], keep='last')
        
    logging.info(f"Ratings count after dropping duplicates: {len(ratings_clean)}")
    
    # Count ratings per movie
    ratings_per_movie = ratings_clean.groupby('movieId').size()
    
    # Identify movies that meet the threshold
    popular_movies = ratings_per_movie[ratings_per_movie >= min_movie_ratings].index
    
    # Filter the dataframe
    filtered_ratings = ratings_clean[ratings_clean['movieId'].isin(popular_movies)]
    
    logging.info(f"Filtered ratings count (threshold >= {min_movie_ratings}): {len(filtered_ratings)}")
    
    return filtered_ratings

def merge_datasets(movies_df: pd.DataFrame, ratings_df: pd.DataFrame) -> pd.DataFrame:
    """
    Merges the cleaned movies and ratings datasets on 'movieId'.
    """
    merged_df = pd.merge(ratings_df, movies_df, on='movieId', how='inner')
    logging.info(f"Datasets merged successfully. Final shape: {merged_df.shape}")
    
    return merged_df

def create_movie_mappings(movies_df: pd.DataFrame) -> tuple:
    """
    Creates mapping dictionaries between matrix integer indices and actual movieIds.
    Useful for content-based filtering where matrix rows correspond to movies.
    """
    # Reset index to ensure it aligns perfectly with matrix row indices (0 to N-1)
    df_reset = movies_df.reset_index(drop=True)
    
    # Creates {0: 1, 1: 3, 2: 6, ...} mapping matrix row index back to movieId
    index_to_movie_id = df_reset['movieId'].to_dict()
    
    # Creates {1: 0, 3: 1, 6: 2, ...} mapping movieId to matrix row index
    movie_id_to_index = {v: k for k, v in index_to_movie_id.items()}
    
    logging.info(f"Created index mappings for {len(movie_id_to_index)} movies.")
    
    return movie_id_to_index, index_to_movie_id

from scipy.sparse import csr_matrix

def build_user_item_matrix(merged_df: pd.DataFrame):
    """
    Builds a sparse user-item ratings matrix.
    Rows = Users, Columns = Movies
    """
    # Create unique mappings for users to ensure matrix row indices are continuous
    user_ids = merged_df['userId'].unique()
    user_id_to_index = {uid: i for i, uid in enumerate(user_ids)}
    
    # Map movieId to the matrix columns
    movie_ids = merged_df['movieId'].unique()
    movie_id_to_index = {mid: i for i, mid in enumerate(movie_ids)}
    
    # Map the IDs to their new indices
    rows = merged_df['userId'].map(user_id_to_index)
    cols = merged_df['movieId'].map(movie_id_to_index)
    
    # Create the CSR matrix
    user_item_matrix = csr_matrix((merged_df['rating'], (rows, cols)), 
                                  shape=(len(user_ids), len(movie_ids)))
    
    logging.info(f"Sparse user-item matrix built with shape: {user_item_matrix.shape}")
    return user_item_matrix, user_id_to_index, movie_id_to_index