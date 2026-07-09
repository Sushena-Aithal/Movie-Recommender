import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import difflib
import pickle
import os

def create_metadata_soup(movies_path: str, tags_path: str):
    print("1. Loading movies and tags...")
    movies_df = pd.read_csv(movies_path)
    tags_df = pd.read_csv(tags_path)
    
    movies_df['genres'] = movies_df['genres'].str.replace('|', ' ')
    
    print("2. Processing user tags...")
    tags_df['tag'] = tags_df['tag'].astype(str).fillna('')
    grouped_tags = tags_df.groupby('movieId')['tag'].apply(lambda x: ' '.join(x)).reset_index()
    
    print("3. Merging datasets...")
    movies_df = movies_df.merge(grouped_tags, on='movieId', how='left')
    movies_df['tag'] = movies_df['tag'].fillna('')
    
    print("4. Cooking the soup...")
    movies_df['metadata_soup'] = movies_df['genres'] + " " + movies_df['tag']
    movies_df = movies_df.drop(columns=['genres', 'tag'])
    
    return movies_df

def vectorize_soup(movies_df):
    print("5. Initializing TF-IDF Vectorizer...")
    tfidf = TfidfVectorizer(stop_words='english')
    
    print("6. Converting text to vectors...")
    tfidf_matrix = tfidf.fit_transform(movies_df['metadata_soup'])
    return tfidf_matrix

def calculate_similarity(tfidf_matrix):
    print("7. Calculating Cosine Similarity Matrix...")
    cosine_sim = cosine_similarity(tfidf_matrix, tfidf_matrix)
    print("✅ Similarity Matrix built!")
    return cosine_sim

def save_models(tfidf_matrix, cosine_sim, movies_df):
    """Saves the TF-IDF matrix, Similarity matrix, and DataFrame to artifacts/"""
    print("8. Saving production models to disk...")
    os.makedirs('artifacts', exist_ok=True)
    
    # Save both matrices into the requested single file
    with open('artifacts/content_similarity.pkl', 'wb') as f:
        pickle.dump({
            'tfidf_matrix': tfidf_matrix,
            'cosine_sim': cosine_sim
        }, f)
        
    # We still save the dataframe as the UI will need it to map IDs to titles
    with open('artifacts/movies_df.pkl', 'wb') as f:
        pickle.dump(movies_df, f)
        
    print("✅ Models saved successfully in the /artifacts directory!")

def get_recommendations(search_query: str, cosine_sim, movies_df, top_n=5):
    """The recommendation engine with robust edge-case handling!"""
    
    exact_matches = movies_df[movies_df['title'].str.lower() == search_query.lower()]
    
    if not exact_matches.empty:
        idx = exact_matches.index[0]
        matched_title = exact_matches.iloc[0]['title']
    else:
        substring_matches = movies_df[movies_df['title'].str.contains(search_query, case=False, na=False)]
        all_titles = movies_df['title'].tolist()
        close_matches = difflib.get_close_matches(search_query, all_titles, n=1, cutoff=0.5)
        
        if not substring_matches.empty:
            matched_title = substring_matches.iloc[0]['title']
            idx = substring_matches.index[0]
            print(f"⚠️ Exact match not found. Assuming you meant: '{matched_title}'")
        elif close_matches:
            matched_title = close_matches[0]
            idx = movies_df[movies_df['title'] == matched_title].index[0]
            print(f"⚠️ Exact match not found. Assuming you meant: '{matched_title}'")
        else:
            return [f"❌ Error: Could not find any movie matching '{search_query}'. Please try another title."]
    
    sim_scores = list(enumerate(cosine_sim[idx]))
    sim_scores = sorted(sim_scores, key=lambda x: x[1], reverse=True)
    
    sim_scores = sim_scores[1:top_n+1]
    
    movie_indices = [i[0] for i in sim_scores]
    return movies_df['title'].iloc[movie_indices].tolist()


if __name__ == "__main__":
    # 1. Build the data
    movies_df = create_metadata_soup('data/raw/movies.csv', 'data/raw/tags.csv')
    
    # 2. Turn it into math
    tfidf_matrix = vectorize_soup(movies_df)
    
    # 3. Calculate relationships
    cosine_sim = calculate_similarity(tfidf_matrix)
    
    # 4. Export the models to the new artifacts folder
    save_models(tfidf_matrix, cosine_sim, movies_df)
    
    # 5. TEST THE ENGINE
    print("\n===========================================")
    print("🎬 AI RECOMMENDATION ENGINE ACTIVATED 🎬")
    print("===========================================\n")
    
    test_movie = 'matrix' 
    print(f"Because you watched: {test_movie}")
    print("We recommend:")
    
    recommendations = get_recommendations(test_movie, cosine_sim, movies_df, top_n=5)
    
    for i, movie in enumerate(recommendations, 1):
        print(f"{i}. {movie}")