import chromadb

chroma_client = chromadb.PersistentClient(
    path="./chroma_db"
)



chroma_client.delete_collection(
    name="multi_pdf_collection"
)

collection = chroma_client.create_collection(
    name="multi_pdf_collection",
    metadata={"hnsw:space": "cosine"} #Hierarchical Navigable Small World.
)