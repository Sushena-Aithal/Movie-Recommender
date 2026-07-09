import os
import json
import time
import requests
import pandas as pd
import logging
from dotenv import load_dotenv

# Load variables from the .env file into the environment
load_dotenv()

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s')

# --- CONFIGURATION ---
TMDB_API_KEY = os.getenv("TMDB_API_KEY")
CACHE_FILE = "data/processed/tmdb_cache.json"


def load_cache() -> dict:
    """Loads the existing cache if it exists to avoid redundant API calls."""
    if os.path.exists(CACHE_FILE):
        with open(CACHE_FILE, 'r') as f:
            return json.load(f)
    return {}

def save_cache(cache: dict):
    """Saves the current state of the dictionary to the JSON cache file."""
    os.makedirs(os.path.dirname(CACHE_FILE), exist_ok=True)
    with open(CACHE_FILE, 'w') as f:
        json.dump(cache, f, indent=4)

def fetch_movie_data(tmdb_id: int) -> dict:
    """Hits the TMDB API using a proxy to get the overview and poster."""
    url = f"https://api.themoviedb.org/3/movie/{tmdb_id}?api_key={TMDB_API_KEY}&language=en-US"
    
    try:
        # NOTICE: We added the proxies=PROXIES parameter here!
        response = requests.get(url, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            poster_path = data.get('poster_path')
            poster_url = f"https://image.tmdb.org/t/p/w500{poster_path}" if poster_path else None
            
            return {
                "overview": data.get('overview', "No overview available."),
                "poster_url": poster_url
            }
        elif response.status_code == 404:
            logging.warning(f"TMDB ID {tmdb_id} not found (404).")
            return {"overview": "Not found.", "poster_url": None}
        else:
            logging.error(f"Error {response.status_code} for TMDB ID {tmdb_id}")
            return None
            
    except requests.RequestException as e:
        logging.error(f"Request failed for TMDB ID {tmdb_id}: {e}")
        return None

def run_fetch_pipeline(links_csv_path: str):
    """Main pipeline to iterate through movies, fetch data, and update the cache."""
    if not TMDB_API_KEY:
        logging.error("TMDB_API_KEY is missing! Did you set it in your .env file?")
        return

    logging.info("Loading links.csv...")
    links_df = pd.read_csv(links_csv_path)
    links_df = links_df.dropna(subset=['tmdbId'])
    links_df['tmdbId'] = links_df['tmdbId'].astype(int)
    
    cache = load_cache()
    new_fetches = 0
    
    logging.info(f"Loaded {len(cache)} existing entries from cache.")
    
    for index, row in links_df.iterrows():
        movie_id = str(int(row['movieId']))
        tmdb_id = row['tmdbId']
        
        if movie_id in cache:
            continue
            
        logging.info(f"Fetching data for MovieLens ID: {movie_id} (TMDB ID: {tmdb_id})")
        movie_data = fetch_movie_data(tmdb_id)
        
        if movie_data is not None:
            cache[movie_id] = movie_data
            new_fetches += 1
            
            if new_fetches % 100 == 0:
                save_cache(cache)
                logging.info(f"--- Cache saved. {new_fetches} new movies fetched so far. ---")
                
        # Proxies can be slow, so we keep the sleep timer
        time.sleep(0.25)
        
    save_cache(cache)
    logging.info(f"Finished! Fetched {new_fetches} new movies. Cache is fully updated.")

if __name__ == "__main__":
    LINKS_PATH = "data/raw/links.csv" 
    run_fetch_pipeline(LINKS_PATH)