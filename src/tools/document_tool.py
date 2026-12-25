
import json
from src.retriever import retrieve_documents
from langchain_core.tools import tool
from src.core.logger import logger



def create_document_search_tool(embedding_model):

    @tool
    def search_financial_documents(question: str) -> str:
        """
        Search the user's uploaded financial PDF documents.

        Args:
            question: The financial question to search for.
        """

        try:
            results = retrieve_documents(
                question,
                embedding_model,
                limit=5
            )
        except Exception:
            logger.exception("Document retrieval failed")


        if not results:
            return "No relevant financial documents found."

        documents = []

        for result in results:
            documents.append({
                "page": result.payload["page_number"],
                "text": result.payload["chunk_text"],
                "score": result.score
            })

        return json.dumps(documents)

    return search_financial_documents
