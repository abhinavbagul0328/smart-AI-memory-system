import requests
import json
import sys

# Configuration
MEMORY_API_URL = "http://127.0.0.1:8000/query"
OLLAMA_API_URL = "http://127.0.0.1:11434/api/generate"
OLLAMA_MODEL = "llama3"

def query_memory_system(user_query: str) -> str:
    """Sends the user's question to our Smart Memory API to retrieve exact facts."""
    print(f"\n[Agent] 🔍 Searching Smart Memory System for: '{user_query}'...")
    try:
        response = requests.post(MEMORY_API_URL, json={"query": user_query})
        response.raise_for_status()
        data = response.json()
        
        if data.get("status") == "success" and data.get("results"):
            # Format the raw data retrieved from memory
            results = data["results"]
            context_blocks = []
            
            print(f"[Agent] ✅ Found {len(results)} exact matches from partition: {data['partition']}")
            
            for res in results:
                if "row_data" in res:
                    context_blocks.append(json.dumps(res["row_data"], indent=2))
                elif "content" in res:
                    context_blocks.append(res["content"])
                    
            return "\n".join(context_blocks)
        else:
            print("[Agent] ⚠️ No exact matches found in memory.")
            return ""
            
    except Exception as e:
        print(f"[Agent] ❌ Error contacting Memory API: {e}")
        print("[Agent] Ensure the FastAPI server is running (uvicorn data-layer.src.api.main:app --host 127.0.0.1 --port 8000)")
        return ""

def ask_ollama(user_query: str, context: str):
    """Feeds the retrieved context and the user query to the local Llama3 model."""
    
    if context:
        prompt = f"""You are an intelligent assistant connected to a Smart Memory System.
I asked you a question, and the Memory System retrieved the following exact raw data to help you answer:

--- RAW MEMORY DATA ---
{context}
--- END RAW DATA ---

Based ONLY on the raw data provided above, please answer my question accurately and concisely.

User Question: {user_query}
"""
    else:
        prompt = f"""You are a helpful assistant. Please answer the following question:
{user_query}"""

    print("\n[Llama3] 🧠 Thinking...")
    
    payload = {
        "model": OLLAMA_MODEL,
        "prompt": prompt,
        "stream": True  # Stream the response like ChatGPT
    }
    
    try:
        response = requests.post(OLLAMA_API_URL, json=payload, stream=True)
        response.raise_for_status()
        
        print("\n🤖 Llama3 Response:")
        for line in response.iter_lines():
            if line:
                chunk = json.loads(line)
                if "response" in chunk:
                    # Print word by word without newlines
                    sys.stdout.write(chunk["response"])
                    sys.stdout.flush()
        print("\n")
        
    except Exception as e:
        print(f"\n[Llama3] ❌ Error connecting to Ollama: {e}")
        print("[Llama3] Ensure Ollama is running in the background.")

def extract_search_terms(user_query: str) -> str:
    """Uses Llama3 to extract a concise search query from the conversational input."""
    prompt = f"""You are a query rewriting assistant for a database search engine.
Extract the key search terms from the following user query. 
Return ONLY the search terms as a simple space-separated string, nothing else. Do not include quotes or conversational filler.

User Query: {user_query}
Search Terms:"""

    payload = {
        "model": OLLAMA_MODEL,
        "prompt": prompt,
        "stream": False
    }
    
    try:
        response = requests.post(OLLAMA_API_URL, json=payload)
        response.raise_for_status()
        data = response.json()
        search_terms = data.get("response", "").strip()
        
        # Fallback if the model writes a full sentence
        if len(search_terms) > 50 or "I can help" in search_terms:
            return user_query
            
        print(f"[Agent] 🔄 Transformed query to keywords: '{search_terms}'")
        return search_terms
    except Exception as e:
        print(f"[Agent] ⚠️ Failed to transform query: {e}. Falling back to original.")
        return user_query

def main():
    print("======================================================")
    print("🤖 Welcome to the Llama3 + Smart Memory Agent!")
    print("======================================================")
    print("Type your question below (or type 'exit' to quit).\n")
    
    while True:
        try:
            user_query = input("You: ")
            if user_query.lower() in ['exit', 'quit']:
                break
            if not user_query.strip():
                continue
                
            # 1. Transform the conversational query into search terms using the LLM
            search_terms = extract_search_terms(user_query)
            if not search_terms:
                search_terms = user_query
                
            # 2. Fetch exact facts from our vector DB / Search Engine using the extracted terms
            context = query_memory_system(search_terms)
            
            # 3. Let Llama3 read the facts and answer the ORIGINAL question
            ask_ollama(user_query, context)
            print("-" * 50)
            
        except KeyboardInterrupt:
            break

if __name__ == "__main__":
    main()
