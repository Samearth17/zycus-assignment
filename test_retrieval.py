from app.services.retrieval_service import KnowledgeBaseRetriever


retriever = KnowledgeBaseRetriever()

query = """
Our production users cannot login through SSO.
Authentication keeps failing for the entire company.
"""

results = retriever.retrieve(query)

for result in results:
    print("\n------------------------")
    print("Title:", result["title"])
    print("Path:", result["path"])
    print("Similarity:", result["similarity_score"])