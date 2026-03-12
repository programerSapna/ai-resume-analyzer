from src.vectorstore import FaissVectorStore

store = FaissVectorStore("faiss_store")
store.load()

query = "what is null move in chess"
print(f"Query: {query}")
results = store.query(query, top_k=10)
for r in results:
    print(f"Distance: {r['distance']}, Text snippet: {r['metadata']['text'][:50]}...")
