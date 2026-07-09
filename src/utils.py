import pandas as pd
import difflib

def get_movie_id(search_query: str, movies_df: pd.DataFrame) -> tuple:
    """
    Converts a user's text search into a precise movieId.
    
    Returns:
        tuple: (movieId, matched_title) or (None, None) if not found.
    """
    all_titles = movies_df['title'].tolist()
    
    # 1. Exact Match (Case-Insensitive)
    exact_matches = movies_df[movies_df['title'].str.lower() == search_query.lower()]
    
    if not exact_matches.empty:
        matched_title = exact_matches.iloc[0]['title']
        movie_id = exact_matches.iloc[0]['movieId']
        return movie_id, matched_title
        
    # 2. Substring Match (e.g., "batman" -> "Batman (1989)")
    substring_matches = movies_df[movies_df['title'].str.contains(search_query, case=False, na=False)]
    
    if not substring_matches.empty:
        matched_title = substring_matches.iloc[0]['title']
        movie_id = substring_matches.iloc[0]['movieId']
        print(f"⚠️ Assuming you meant: '{matched_title}'")
        return movie_id, matched_title
        
    # 3. Fuzzy Typo Match (e.g., "jumanji" -> "Jumanji (1995)")
    close_matches = difflib.get_close_matches(search_query, all_titles, n=1, cutoff=0.5)
    
    if close_matches:
        matched_title = close_matches[0]
        movie_id = movies_df[movies_df['title'] == matched_title].iloc[0]['movieId']
        print(f"⚠️ Assuming you meant: '{matched_title}'")
        return movie_id, matched_title
        
    # 4. Total Failure
    print(f"❌ Error: Could not find any movie matching '{search_query}'.")
    return None, None

if __name__ == "__main__":
    # Quick test to ensure it works
    print("Loading movies.csv for test...")
    df = pd.read_csv('data/raw/movies.csv')
    
    test_title = "pulp fictin" # Intentional typo
    print(f"\nSearching for: '{test_title}'")
    
    m_id, m_title = get_movie_id(test_title, df)
    
    if m_id:
        print(f"✅ Success! ID: {m_id} | Title: {m_title}")