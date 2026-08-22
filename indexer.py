import numpy as np
import pyarrow as pa
import lancedb
from typing import List, Dict, Any
from sentence_transformers import SentenceTransformer
import tiktoken

class MultiStrategyChunker:
    def __init__(self, model_name: str = "sentence-transformers/all-MiniLM-L6-v2"):
        self.encoder = SentenceTransformer(model_name)
        self.tokenizer = tiktoken.get_encoding("cl100k_base")

    # Strategy 1: Fixed Overlapping Sliding Window
    def sliding_window_chunk(self, text: str, chunk_size: int = 256, overlap: int = 50) -> List[Dict[str, Any]]:
        tokens = self.tokenizer.encode(text)
        chunks = []
        start = 0
        while start < len(tokens):
            end = min(start + chunk_size, len(tokens))
            chunk_text = self.tokenizer.decode(tokens[start:end])
            chunks.append({
                "text": chunk_text,
                "strategy": "sliding_window",
                "token_count": end - start
            })
            if end == len(tokens):
                break
            start += chunk_size - overlap
        return chunks

    # Strategy 2: Semantic Distance Breakpoint Splitting
    def semantic_chunk(self, text: str, threshold: float = 0.65) -> List[Dict[str, Any]]:
        sentences = [s.strip() for s in text.split(".") if s.strip()]
        if not sentences:
            return []
        
        embeddings = self.encoder.encode(sentences)
        chunks = []
        current_chunk = [sentences[0]]
        
        for i in range(len(sentences) - 1):
            sim = np.dot(embeddings[i], embeddings[i+1]) / (
                np.linalg.norm(embeddings[i]) * np.linalg.norm(embeddings[i+1])
            )
            if sim >= threshold:
                current_chunk.append(sentences[i+1])
            else:
                chunks.append({
                    "text": ". ".join(current_chunk) + ".",
                    "strategy": "semantic_boundary",
                    "similarity_score": float(sim)
                })
                current_chunk = [sentences[i+1]]
                
        if current_chunk:
            chunks.append({
                "text": ". ".join(current_chunk) + ".",
                "strategy": "semantic_boundary",
                "similarity_score": 1.0
            })
        return chunks

    # Strategy 3: Metadata-Aware Hierarchical Chunking
    def metadata_hierarchical_chunk(self, doc_id: str, language: str, text: str) -> List[Dict[str, Any]]:
        base_chunks = self.sliding_window_chunk(text, chunk_size=128, overlap=20)
        for idx, chunk in enumerate(base_chunks):
            chunk["strategy"] = "metadata_hierarchical"
            chunk["doc_id"] = doc_id
            chunk["language"] = language
            chunk["chunk_index"] = idx
            chunk["header_context"] = f"DocID:{doc_id} | Lang:{language} | Part {idx+1}"
        return base_chunks


class VectorDBManager:
    def __init__(self, db_path: str = "./lancedb_msmarco"):
        self.db = lancedb.connect(db_path)
        self.encoder = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
        self.table_name = "msmarco_chunks"
        
    def init_table(self):
        schema = pa.schema([
            pa.field("vector", pa.list_(pa.float32(), 384)),
            pa.field("text", pa.string()),
            pa.field("doc_id", pa.string()),
            pa.field("language", pa.string()),
            pa.field("strategy", pa.string())
        ])
        return self.db.create_table(self.table_name, schema=schema, mode="overwrite")

    def insert_documents(self, documents: List[Dict[str, Any]]):
        table = self.db.open_table(self.table_name)
        records = []
        for doc in documents:
            vector = self.encoder.encode(doc["text"]).tolist()
            records.append({
                "vector": vector,
                "text": doc["text"],
                "doc_id": doc.get("doc_id", "unknown"),
                "language": doc.get("language", "en"),
                "strategy": doc["strategy"]
            })
        table.add(records)

    def search(self, query: str, top_k: int = 3):
        table = self.db.open_table(self.table_name)
        query_vector = self.encoder.encode(query).tolist()
        return table.search(query_vector).limit(top_k).to_pandas()