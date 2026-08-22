import numpy as np
import time
from indexer import VectorDBManager

def run_latency_benchmark(queries: list[str]):
    db = VectorDBManager()
    latencies = []
    
    for q in queries:
        t0 = time.perf_counter()
        _ = db.search(q, top_k=3)
        t1 = time.perf_counter()
        latencies.append((t1 - t0) * 1000)
    
    p50 = np.percentile(latencies, 50)
    p70 = np.percentile(latencies, 70)
    p100 = np.percentile(latencies, 100)
    
    print("\n--- Retrieval Latency Analytics (ms) ---")
    print(f"Total Runs: {len(queries)}")
    print(f"P50  Latency: {p50:.2f} ms")
    print(f"P70  Latency: {p70:.2f} ms")
    print(f"P100 Latency: {p100:.2f} ms")
    print("----------------------------------------\n")

if __name__ == "__main__":
    sample_queries = ["What is photosynthesis?", "Who won the World Cup 2018?", "How to calculate speed?"] * 35
    run_latency_benchmark(sample_queries)