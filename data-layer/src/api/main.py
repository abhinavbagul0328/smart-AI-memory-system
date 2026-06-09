from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import sys
import os
import pandas as pd

# Fix path to allow imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from indexer.chroma_store import HybridIndexer
from query_planner.planner import MultiNodeQueryPlanner

app = FastAPI(title="Smart AI Memory API", description="API for querying the structured memory system.")

# Initialize the backend systems
try:
    print("Initializing Vector DB and Query Planner...")
    indexer = HybridIndexer()
    planner = MultiNodeQueryPlanner(indexer)
    
    # Load sample raw data to keep the POC working
    csv_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../data/sample_attendance.csv'))
    raw_df = pd.read_csv(csv_path) if os.path.exists(csv_path) else None
    
    # Mock text chunks
    mock_text_chunks = [
        "Astronauts train for years to prepare for the harsh environment of zero gravity.",
        "Mars rovers have discovered evidence that liquid water once flowed on the red planet.",
        "The vast expanse of the cosmos contains billions of galaxies.",
        "Supernovas are massive explosions that occur at the end of a star's life cycle.",
        "A black hole is a region of spacetime where gravity is so strong that nothing can escape."
    ]
except Exception as e:
    print(f"Failed to initialize backend: {e}")
    indexer, planner, raw_df, mock_text_chunks = None, None, None, None

class QueryRequest(BaseModel):
    query: str

@app.get("/")
def read_root():
    return {"status": "online", "system": "Smart AI Memory Engine"}

@app.post("/query")
def execute_query(request: QueryRequest):
    """
    Accepts a natural language query, orchestrates the search via Vector DB and TF-IDF Search Engine, 
    and returns the specific answer facts.
    """
    if not planner:
        raise HTTPException(status_code=500, detail="Backend failed to initialize.")
        
    try:
        result = planner.execute_query(
            query=request.query, 
            raw_df=raw_df, 
            mock_text_chunks=mock_text_chunks
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Note: You can run this file directly using `uvicorn main:app --reload`
