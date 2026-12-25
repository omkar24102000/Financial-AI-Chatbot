
from src.rag_ingestion_pipeline.qdrant_store import (
    client,
    COLLECTION_NAME
)


def retrieve_documents(question, embedding_model, limit=1):

    query_vector = embedding_model.generate_embedding(
        question
    )
    print(query_vector)

    results = client.query_points(
        collection_name=COLLECTION_NAME,

        query=query_vector,

        limit=limit,

        with_payload=True
    )

    # for result in results.points:
    #
    #     print("\nSimilarity score:", result.score)
    #
    #     print("Page:", result.payload["page_number"])
    #
    #     print("Text:", result.payload["chunk_text"])

    print(results)

    return results.points
