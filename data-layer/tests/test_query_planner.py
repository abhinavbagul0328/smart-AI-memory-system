import os
import sys
import pandas as pd

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))

from indexer.chroma_store import HybridIndexer
from query_planner.planner import MultiNodeQueryPlanner

def main():
    print("--- Smart AI Memory System: End-to-End Query Test ---")
    
    # 1. Initialize DB and Planner
    indexer = HybridIndexer()
    planner = MultiNodeQueryPlanner(indexer)
    
    # 2. Load the raw dataset for the Search Engine to use
    csv_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '../data/sample_attendance.csv'))
    print(f"Loading raw dataset: {csv_path}")
    raw_df = pd.read_csv(csv_path)
    
    # 3. Create some mock text chunks for testing the text search
    # These represent the chunks belonging to a specific text partition
    mock_text_chunks = [
        "Astronauts train for years to prepare for the harsh environment of zero gravity.",
        "Mars rovers have discovered evidence that liquid water once flowed on the red planet.",
        "The vast expanse of the cosmos contains billions of galaxies.",
        "Supernovas are massive explosions that occur at the end of a star's life cycle."
    ]

    print("\n---------------------------------------------------------")
    
    # Test 1: CSV Query
    q1 = "Find me a student looking for a Software Engineering role who has 0 backlogs in a tier 1 college."
    print(f"User Query: {q1}\n")
    
    result1 = planner.execute_query(query=q1, raw_df=raw_df)
    
    if result1['status'] == 'success':
        print(f"\nFinal Search Engine Results (Top 2):")
        for i, res in enumerate(result1['results'][:2]):
            print(f"  [{i+1}] Score {res['score']}: {res['row_data']}")
    
    print("\n---------------------------------------------------------")
    
    # Test 2: Text Query
    q2 = "What happens at the end of a star's life cycle?"
    print(f"User Query: {q2}\n")
    
    result2 = planner.execute_query(query=q2, mock_text_chunks=mock_text_chunks)
    
    if result2['status'] == 'success':
        print(f"\nFinal Search Engine Results (Top 1):")
        for i, res in enumerate(result2['results'][:1]):
            print(f"  [{i+1}] Score {res['score']}: {res['content']}")

if __name__ == "__main__":
    main()
