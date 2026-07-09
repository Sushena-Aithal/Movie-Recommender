import os
import requests
from dotenv import load_dotenv

# Load variables from the .env file into the system
load_dotenv()

class TMDBClient:
    def __init__(self):
        # Grab the secret key we saved in your .env file
        self.api_key = os.getenv("TMDB_API_KEY")
        self.base_api_url = "https://api.themoviedb.org/3"
        self.base_image_url = "https://image.tmdb.org/t/p/w500" 

    def fetch_movie_metadata(self, tmdb_id):
        """Fetches movie title, overview, and poster URL from TMDB."""
        if not self.api_key:
            raise ValueError("TMDB_API_KEY is missing. Check your .env file.")

        endpoint = f"{self.base_api_url}/movie/{tmdb_id}?api_key={self.api_key}"
        
        try:
            response = requests.get(endpoint, timeout=5)
            if response.status_code == 200:
                data = response.json()
                return {
                    "title": data.get('title'),
                    "overview": data.get('overview'),
                    "poster_url": f"{self.base_image_url}{data.get('poster_path')}" if data.get('poster_path') else None
                }
            else:
                return None
        except Exception as e:
            print(f"Network error: {e}")
            return None

if __name__ == "__main__":
    # Test block to verify it works
    client = TMDBClient()
    print("Testing TMDB Connection...")
    
    # ID 1371 is the movie "Rocky"
    movie_info = client.fetch_movie_metadata(tmdb_id=1371)
    
    if movie_info:
        print("\n✅ Success! Here is the data:")
        for key, value in movie_info.items():
            print(f"{key.capitalize()}: {value}")