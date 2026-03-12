import os
import faiss
import numpy as np
import pickle
import json
from typing import List, Any, Dict
from sentence_transformers import SentenceTransformer
from .embedding import EmbeddingPipeline

class FaissVectorStore:
    def __init__(self, persist_dir: str = "FILES/faiss_store", embedding_model: str = "all-MiniLM-L6-v2", chunk_size: int = 1000, chunk_overlap: int = 200):
        self.persist_dir = persist_dir
        os.makedirs(self.persist_dir, exist_ok=True)
        self.index = None
        self.metadata = []
        self.processed_files = {}  # Registry of {file_path: timestamp}
        self.embedding_model = embedding_model
        self.model = SentenceTransformer(embedding_model)
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        print(f"[INFO] Loaded embedding model: {embedding_model}")

    def add_documents(self, documents: List[Any]):
        """
        Adds new documents to the existing index.
        Renamed/Aliased from build_from_documents for clarity, 
        but functionally similar for incremental updates.
        """
        if not documents:
            print("[INFO] No documents to add.")
            return

        print(f"[INFO] Processing {len(documents)} documents...")
        emb_pipe = EmbeddingPipeline(model_name=self.embedding_model, chunk_size=self.chunk_size, chunk_overlap=self.chunk_overlap)
        chunks = emb_pipe.chunk_documents(documents)
        
        if not chunks:
            print("[WARNING] No chunks generated from documents.")
            return

        embeddings = emb_pipe.embed_chunks(chunks)
        metadatas = [{"text": chunk.page_content} for chunk in chunks]
        self.add_embeddings(np.array(embeddings).astype('float32'), metadatas)
        self.save()

    def build_from_documents(self, documents: List[Any]):
        """Legacy wrapper for add_documents."""
        self.add_documents(documents)

    def add_embeddings(self, embeddings: np.ndarray, metadatas: List[Any] = None):
        if embeddings.shape[0] == 0:
            print("[WARNING] No embeddings to add. Skipping.")
            return
        dim = embeddings.shape[1]
        if self.index is None:
            self.index = faiss.IndexFlatL2(dim)
        self.index.add(embeddings)
        if metadatas:
            self.metadata.extend(metadatas)
        print(f"[INFO] Added {embeddings.shape[0]} vectors to Faiss index.")

    def update_registry(self, new_registry: Dict[str, float]):
        """Updates the processed files registry with new/updated files."""
        self.processed_files.update(new_registry)
        self.save()

    def save(self):
        faiss_path = os.path.join(self.persist_dir, "faiss.index")
        meta_path = os.path.join(self.persist_dir, "metadata.pkl")
        reg_path = os.path.join(self.persist_dir, "processed_files.json")
        
        faiss.write_index(self.index, faiss_path)
        with open(meta_path, "wb") as f:
            pickle.dump(self.metadata, f)
        with open(reg_path, "w") as f:
            json.dump(self.processed_files, f, indent=4)
            
        print(f"[INFO] Saved Faiss index, metadata, and registry to {self.persist_dir}")

    def load(self):
        faiss_path = os.path.join(self.persist_dir, "faiss.index")
        meta_path = os.path.join(self.persist_dir, "metadata.pkl")
        reg_path = os.path.join(self.persist_dir, "processed_files.json")
        
        if not os.path.exists(faiss_path):
             raise ValueError(f"Index file not found: {faiss_path}")

        self.index = faiss.read_index(faiss_path)
        if self.index is None:
             raise ValueError(f"Failed to load Faiss index from {faiss_path}")
             
        with open(meta_path, "rb") as f:
            self.metadata = pickle.load(f)
            
        if os.path.exists(reg_path):
            with open(reg_path, "r") as f:
                self.processed_files = json.load(f)
        else:
            self.processed_files = {}
            
        print(f"[INFO] Loaded Faiss index ({self.index.ntotal} vectors) from {self.persist_dir}")

    def search(self, query_embedding: np.ndarray, top_k: int = 5):
        if self.index is None or self.index.ntotal == 0:
            return []
        D, I = self.index.search(query_embedding, top_k)
        results = []
        for idx, dist in zip(I[0], D[0]):
            if idx < 0 or idx >= len(self.metadata):
                continue
            meta = self.metadata[idx]
            results.append({"index": int(idx), "distance": float(dist), "metadata": meta})
        return results

    def query(self, query_text: str, top_k: int = 5):
        query_emb = self.model.encode([query_text]).astype('float32')
        print(f"[INFO] Querying vector store for: '{query_text}'")
        return self.search(query_emb, top_k=top_k)

if __name__ == "__main__":
    from data_loader import load_all_documents
    docs = load_all_documents("data") 
    store = FaissVectorStore("faiss_store")
    store.add_documents(docs)
    store.load()
    print(store.query("What is Min max ?", top_k=3))
