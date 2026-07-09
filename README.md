# 🎬 Hybrid Movie Recommendation Engine

## 🎯 Problem Statement
In the era of endless streaming options, users frequently experience "choice paralysis" due to massive information overload. Furthermore, traditional recommendation algorithms typically struggle with two major flaws: the **Cold-Start Problem** (the inability to recommend new movies that lack historical user ratings) and the **Filter Bubble** (recommending overly homogenous content based on narrow past behavior). 

This project engineers a robust solution by implementing a **Hybrid Recommendation Architecture**. By fusing **Content-Based Filtering** (leveraging TF-IDF vectorization on movie metadata to handle new/niche items) with **Collaborative Filtering** (utilizing Matrix Factorization via SVD to uncover deep, latent user behavioral patterns), this system delivers highly personalized, diverse, and mathematically optimized cinematic suggestions.


## 🛠️ How to Start the Application

### ⚡ 1-Click Startup (Windows)
We have provided an automated startup script! Simply double-click the `start.bat` file in the root directory. 
It will automatically:
1. Activate your Python virtual environment (`venv`)
2. Boot up the FastAPI backend
3. Start the React frontend server in a separate window

### 🖥️ Manual Startup
If you prefer to start them manually, the architecture requires both servers running concurrently.

**1. Start the Backend API (FastAPI)**
Ensure your virtual environment is activated, then boot up the API server:
```bash
# From the root directory:
venv\Scripts\activate
python -m uvicorn api.main:app --host 127.0.0.1 --port 8000
```
*The backend will boot up, load the `.pkl` machine learning artifacts into RAM, and start listening on port `8000`.*

**2. Start the Frontend Web App (React)**
Open a new terminal window, navigate to the `frontend/` directory, and start the Vite development server:
```bash
# Open a new terminal window
cd frontend
npm run dev
```
*The React UI will compile and become available at `http://localhost:5173`. Open this URL in your browser to interact with the engine!*

---

## Content-Based Filtering Engine

The content-based recommendation system operates by analyzing the text-based characteristics of each film. Instead of relying solely on broad genres, the engine constructs a rich "metadata soup" by combining official movie genres with user-generated keywords (tags). This text is mathematically vectorized using a Term Frequency-Inverse Document Frequency (TF-IDF) algorithm, which automatically penalizes overly common words while highlighting unique, defining traits (e.g., "cult classic", "dark comedy"). The engine then calculates the Cosine Similarity across the resulting matrix to instantly identify and recommend movies that share the closest thematic "vibe" to the user's input.

**Example Output:**
* **Search Query:** `Pulp Fiction (1994)`
* **Engine Recommendations:**
  1. *The Big Lebowski (1998)*
  2. *Reservoir Dogs (1992)*
  3. *Django Unchained (2012)*
  4. *Sin City (2005)*
  5. *Kiss Kiss Bang Bang (2005)*

## Collaborative Filtering Engine

The Collaborative Filtering (CF) engine introduces behavioral personalization to the system by analyzing historical rating patterns across the entire user base. Powered by a Singular Value Decomposition (SVD) matrix factorization algorithm, the model identifies deep, latent factors driving user preferences. Instead of just looking at what a user watched, the algorithm discovers unseen correlations—for example, recognizing that users who highly rate complex sci-fi thrillers also tend to enjoy psychological dramas. By mapping both users and movies into this shared latent space, the CF engine generates highly accurate, personalized rating predictions for movies the user has never even interacted with.

## Hybrid Model Architecture

To solve the inherent flaws of standalone algorithms—such as the cold-start problem in CF and the rigid filter bubbles in Content-Based filtering—the system employs a weighted Hybrid Model Architecture. When a user requests a recommendation for a specific movie, the engine mathematically blends the semantic similarity score (Content) with the user's predicted personal enjoyment score (CF). By utilizing a dynamic blend ratio `α` (adjustable in real-time via the UI slider, defaulting to `0.6`), the Hybrid Recommender successfully delivers mathematically personalized recommendations that remain strictly faithful to the thematic context the user is currently browsing.

## Model Evaluation & Performance

The system's performance was rigorously validated using industry-standard recommendation metrics, specifically evaluating Catalog Coverage, Contextual Relevance (Average Cosine Similarity), and Precision/Recall@K across a diverse set of test users. The evaluation exposed a known mathematical paradox: while a pure CF model scores higher on global recall by blindly suggesting popular blockbusters across all genres (Popularity Bias), it severely lacks contextual awareness. The Hybrid Model effectively solved this by increasing Catalog Coverage by over 317% (surfacing thousands of niche, highly-relevant films rather than just popular hits) and achieving a massive 0.531 Contextual Similarity score, definitively proving its ability to balance global personalization with strict semantic relevance.

## 🚀 REST API Documentation

The backend is powered by a lightning-fast, asynchronous **FastAPI** server that pre-loads all machine learning models into RAM at startup. The API is strictly typed using Pydantic, ensuring highly secure and validated JSON responses.

### 1. Movie Search (Autocomplete)
Retrieves movies instantly by partial or exact title match.
* **Endpoint:** `GET /movies/search?q={query}`
* **Example Request:** `GET /movies/search?q=Toy+Story`
* **Example Response:**
  ```json
  {
    "results": [
      {
        "movieId": 1,
        "title": "Toy Story (1995)",
        "genres": ["Adventure", "Animation", "Children", "Comedy", "Fantasy"]
      }
    ]
  }
  ```

### 2. Fetch Movie Details
Retrieves metadata and a dynamic TMDB poster mapping for a specific movie.
* **Endpoint:** `GET /movies/{movie_id}`
* **Example Request:** `GET /movies/1`
* **Example Response:**
  ```json
  {
    "movieId": 1,
    "title": "Toy Story (1995)",
    "genres": ["Adventure", "Animation", "Children", "Comedy", "Fantasy"],
    "tmdbId": 862,
    "poster_url": "https://via.placeholder.com/300x450?text=Toy+Story+(1995)"
  }
  ```

### 3. Content-Based Recommendations
Returns movies that are semantically similar to the target movie, ignoring user history.
* **Endpoint:** `GET /recommend/content/{movie_id}?n={limit}`
* **Example Request:** `GET /recommend/content/1?n=1`
* **Example Response:**
  ```json
  {
    "target_movie_id": 1,
    "algorithm": "content_based",
    "recommendations": [
      {
        "movieId": 2355,
        "title": "Bug's Life, A (1998)",
        "genres": ["Adventure", "Animation", "Children", "Comedy"],
        "similarity_score": 0.4619
      }
    ]
  }
  ```

### 4. Hybrid Personalized Recommendations
Blends the user's personal behavioral history (Collaborative Filtering) with the semantic context of the movie they are currently viewing (Content-Based). The blend ratio `alpha` is fully customizable (0.0 = Content-only, 1.0 = CF-only).
* **Endpoint:** `GET /recommend/user/{user_id}?movie_id={context_id}&n={limit}&alpha={blend_ratio}`
* **Example Request:** `GET /recommend/user/1?movie_id=1&n=1`
* **Example Response:**
  ```json
  {
    "user_id": 1,
    "context_movie_id": 1,
    "algorithm": "hybrid",
    "recommendations": [
      {
        "movieId": 2355,
        "title": "Bug's Life, A (1998)",
        "genres": ["Adventure", "Animation", "Children", "Comedy"],
        "hybrid_score": 0.8171
      }
    ]
  }
  ```