import os
import tarfile
import json
import io
import gzip
from huggingface_hub import HfApi, hf_hub_download
from tqdm import tqdm
from indexer import MultiStrategyChunker, VectorDBManager

def ingest_multilingual_msmarco(max_records: int = 500, batch_size: int = 64):
    print("[*] Inspecting ai4bharat/MSMARCO-XI repository structure...")
    
    api = HfApi()
    repo_files = api.list_repo_files(repo_id="ai4bharat/MSMARCO-XI", repo_type="dataset")
    
    # Filter for viable data files (.json, .jsonl, .tar.gz, .parquet, .tsv, .zip)
    data_files = [f for f in repo_files if any(f.endswith(ext) for ext in [".parquet", ".tar.gz", ".json", ".jsonl", ".tsv", ".gz"])]
    
    if not data_files:
        raise ValueError("No data archive found in repository.")
        
    target_file = data_files[0]
    print(f"[✓] Target file identified: {target_file}")
    
    print(f"[*] Downloading {target_file}...")
    local_path = hf_hub_download(
        repo_id="ai4bharat/MSMARCO-XI",
        filename=target_file,
        repo_type="dataset"
    )
    print(f"[✓] Download complete: {local_path}")

    chunker = MultiStrategyChunker()
    db_manager = VectorDBManager(db_path="./lancedb_msmarco")
    db_manager.init_table()

    all_chunks = []
    processed_count = 0

    # Stream & process based on file type
    def process_entry(doc_id: str, passages_dict: dict):
        nonlocal all_chunks, processed_count
        
        # Detect all Indic languages + English
        languages = {}
        for k, v in passages_dict.items():
            if k.startswith("Translated_passages_"):
                languages[k.replace("Translated_passages_", "")] = v
            elif k == "English_passages":
                languages["en"] = v
            elif k in ["passage_text", "passage", "text"]:
                languages["default"] = v

        for lang, val in languages.items():
            if isinstance(val, list):
                text = " ".join([str(t) for t in val if str(t).strip()])
            else:
                text = str(val).strip()

            if not text:
                continue

            # 1. Sliding Window
            for c in chunker.sliding_window_chunk(text, chunk_size=200, overlap=40):
                c["doc_id"] = doc_id
                c["language"] = lang
                all_chunks.append(c)

            # 2. Semantic Breakpoint
            for c in chunker.semantic_chunk(text, threshold=0.68):
                c["doc_id"] = doc_id
                c["language"] = lang
                all_chunks.append(c)

            # 3. Metadata Hierarchical
            for c in chunker.metadata_hierarchical_chunk(doc_id=doc_id, language=lang, text=text):
                all_chunks.append(c)

        processed_count += 1
        if len(all_chunks) >= batch_size:
            db_manager.insert_documents(all_chunks)
            all_chunks = []

    # Handle .tar.gz / .tgz
    if target_file.endswith((".tar.gz", ".tgz")):
        with tarfile.open(local_path, "r:gz") as tar:
            for member in tar:
                if member.isfile() and member.name.endswith((".json", ".jsonl", ".tsv")):
                    f = tar.extractfile(member)
                    for line in f:
                        if processed_count >= max_records:
                            break
                        try:
                            item = json.loads(line.decode("utf-8"))
                            process_entry(str(item.get("query_id", f"doc_{processed_count}")), item.get("passages", item))
                        except Exception:
                            continue
                if processed_count >= max_records:
                    break

    # Handle .gz or .jsonl
    elif target_file.endswith((".jsonl.gz", ".json.gz")):
        with gzip.open(local_path, "rt", encoding="utf-8") as f:
            for line in f:
                if processed_count >= max_records:
                    break
                try:
                    item = json.loads(line)
                    process_entry(str(item.get("query_id", f"doc_{processed_count}")), item.get("passages", item))
                except Exception:
                    continue

    # Handle raw .json / .jsonl
    elif target_file.endswith((".json", ".jsonl")):
        with open(local_path, "r", encoding="utf-8") as f:
            for line in f:
                if processed_count >= max_records:
                    break
                try:
                    item = json.loads(line)
                    process_entry(str(item.get("query_id", f"doc_{processed_count}")), item.get("passages", item))
                except Exception:
                    continue

    if all_chunks:
        db_manager.insert_documents(all_chunks)

    print(f"\n[✓] Ingestion complete. Successfully parsed & indexed {processed_count} multilingual documents into LanceDB.")

if __name__ == "__main__":
    ingest_multilingual_msmarco(max_records=300)