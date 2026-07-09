from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import logging
import time
import pickle
import pandas as pd
from surprise import dump
import sys

from src.hybrid import HybridRecommender
from api.routes import movies, recommend, users

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    FastAPI lifespan manager. 
    Loads massive ML models and datasets exactly once during server startup into app.state.
    """
    logger.info("FastAPI Startup: Loading ML artifacts into memory...")
    try:
        # Load Datasets
        with open("artifacts/movies_df.pkl", "rb") as f:
            movies_df = pickle.load(f)
            movies_df['title_lower'] = movies_df['title'].str.lower()
            
        links_df = pd.read_csv("data/raw/links.csv")
        raw_movies_df = pd.read_csv("data/raw/movies.csv")
        ratings_df = pd.read_csv("data/raw/ratings.csv")
        
        # Load Models
        with open("artifacts/content_similarity.pkl", "rb") as f:
            content_data = pickle.load(f)
            
        _, svd_model = dump.load("artifacts/svd_model.pkl")
        
        # Boot Engines
        content_engine = HybridRecommender(alpha=0.0)
        content_engine.cf_model = svd_model
        content_engine.content_sim_matrix = content_data['cosine_sim']
        content_engine.movies_df = movies_df
        
        hybrid_engine = HybridRecommender(alpha=0.6)
        hybrid_engine.cf_model = svd_model
        hybrid_engine.content_sim_matrix = content_data['cosine_sim']
        hybrid_engine.movies_df = movies_df
        
        # Mount into global state
        app.state.movies_df = movies_df
        app.state.links_df = links_df
        app.state.raw_movies_df = raw_movies_df
        app.state.ratings_df = ratings_df
        app.state.content_engine = content_engine
        app.state.hybrid_engine = hybrid_engine
        
        logger.info("All ML models successfully loaded into state!")
        yield
        
    except Exception as e:
        logger.error(f"Critical Failure loading ML models: {e}")
        # Allow the app to start even if it fails, but routes will throw 500s.
        app.state.movies_df = pd.DataFrame()
        app.state.links_df = pd.DataFrame()
        app.state.raw_movies_df = pd.DataFrame()
        app.state.ratings_df = pd.DataFrame()
        app.state.content_engine = None
        app.state.hybrid_engine = None
        yield

    logger.info("FastAPI Shutdown: Releasing ML models from memory...")

app = FastAPI(
    title="Hybrid Movie Recommender API",
    description="Backend API for the Hybrid Movie Recommendation Engine.",
    version="1.0.0",
    lifespan=lifespan
)

@app.middleware("http")
async def log_requests(request: Request, call_next):
    """
    Middleware to log every incoming HTTP request and its execution time.
    """
    start_time = time.time()
    
    # Process the request
    response = await call_next(request)
    
    process_time = time.time() - start_time
    logger.info(f"{request.method} {request.url.path} - Status: {response.status_code} - Completed in: {process_time:.4f}s")
    return response

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """
    Global exception handler to ensure all unhandled errors are safely logged 
    and don't leak stack traces to the frontend.
    """
    logger.error(f"Unhandled error on {request.method} {request.url.path}: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"detail": "An internal server error occurred."}
    )

# Enable CORS for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods
    allow_headers=["*"],  # Allows all headers
)

# Include routers
app.include_router(movies.router)
app.include_router(recommend.router)
app.include_router(users.router)

@app.get("/", tags=["Health"])
async def root():
    """
    Root endpoint to verify the API is running.
    """
    return {"message": "Welcome to the Hybrid Movie Recommender API!"}

@app.get("/health", tags=["Health"])
async def health_check(request: Request):
    """
    Health check endpoint for deployment monitoring (AWS/Vercel/Heroku).
    Verifies that the ML models are fully loaded into memory and ready for traffic.
    """
    models_loaded = (
        getattr(request.app.state, 'movies_df', None) is not None and
        not request.app.state.movies_df.empty and
        getattr(request.app.state, 'hybrid_engine', None) is not None
    )
    
    if models_loaded:
        return {"status": "healthy", "models_loaded": True}
    else:
        raise HTTPException(status_code=503, detail="Service Unavailable: Models failed to load.")
