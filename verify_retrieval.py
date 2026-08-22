import time
from indexer import VectorDBManager

def test_retrieval_and_latency():
    db = VectorDBManager(db_path="./lancedb_msmarco")
    
    test_queries = [
        ("What causes global warming?", "en"),
        ("भारत की राजधानी क्या है?", "hi"),
        ("পশ্চিমবঙ্গের প্রধান নদী কি?", "bn"),
        ("Photosynthesis process", "en")
    ]
    
    print("\n--- Verifying Vector Retrieval & Multilingual Chunks ---")
    for q, lang in test_queries:
        t0 = time.perf_counter()
        results = db.search(q, top_k=2)
        elapsed_ms = (time.perf_counter() - t0) * 1000
        
        print(f"\nQuery ({lang}): '{q}' | Retrieved in: {elapsed_ms:.2f} ms")
        if not results.empty:
            for idx, row in results.iterrows():
                print(f"  [{row['strategy']} | Lang: {row['language']}] {row['text'][:90]}... (Dist: {row['_distance']:.3f})")
        else:
            print("  [!] No matches found.")

if __name__ == "__main__":
    test_retrieval_and_latency()
    