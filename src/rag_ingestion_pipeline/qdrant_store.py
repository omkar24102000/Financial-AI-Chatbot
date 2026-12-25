
import uuid

from qdrant_client import QdrantClient
from qdrant_client.models import (
    Distance,
    VectorParams,
    PointStruct
)


COLLECTION_NAME = "financial_documents"


client = QdrantClient(
    url="http://localhost:6333"
)


def create_collection():

    if client.collection_exists(COLLECTION_NAME):

        print("Collection already exists")

        return

    client.create_collection(
        collection_name=COLLECTION_NAME,

        vectors_config=VectorParams(
            size=768,
            distance=Distance.COSINE
        )
    )

    print("Collection created successfully")


def store_embeddings(chunks, embedding_model):

    points = []

    for index, chunk in enumerate(chunks):

        vector = embedding_model.generate_embedding(
            chunk["chunk_text"]
        )

        point_id = str(
            uuid.uuid5(
                uuid.NAMESPACE_URL,
                f"financial-report-{index}"
            )
        )

        points.append(
            PointStruct(
                id=point_id,

                vector=vector,

                payload={
                    "page_number": chunk["page_number"],
                    "chunk_text": chunk["chunk_text"]
                }
            )
        )

    client.upsert(
        collection_name=COLLECTION_NAME,
        points=points,
        wait=True
    )

    print(f"Stored {len(points)} chunks in Qdrant")
