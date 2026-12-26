from pathlib import Path
from functools import lru_cache
from typing import Annotated

import faiss
import numpy as np

from pydantic import Field

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError


mcp = MCPServer("Enterprise Knowledge")

DOCUMENTS_PATH = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "documents"
)

MODEL_NAME = "all-MiniLM-L6-v2"


# ======================================
# HELPER FUNCTIONS
# ======================================

@lru_cache(maxsize=1)
def get_embedding_model():
    """Load the embedding model once per server process."""

    from sentence_transformers import SentenceTransformer

    return SentenceTransformer(MODEL_NAME)


def embed_texts(texts: list[str]) -> np.ndarray:
    """Generate numerical vector embeddings."""

    model = get_embedding_model()

    embeddings = model.encode(
        texts,
        convert_to_numpy=True
    )

    return np.asarray(
        embeddings,
        dtype=np.float32
    )


def chunk_text(
    text: str,
    chunk_size: int = 500,
    overlap: int = 80
) -> list[str]:
    """Split text into overlapping character-based chunks."""

    if chunk_size <= 0 or not 0 <= overlap < chunk_size:
        raise ValueError("Invalid chunk configuration.")

    chunks = []

    start = 0

    while start < len(text):

        end = start + chunk_size

        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        if end >= len(text):
            break

        start = end - overlap

    return chunks


def load_documents(
    policies_only: bool = False
) -> list[dict]:
    """Load and chunk approved text documents."""

    documents = []

    for path in sorted(DOCUMENTS_PATH.glob("*.txt")):

        if policies_only and not path.name.endswith("_policy.txt"):
            continue

        try:
            text = path.read_text(encoding="utf-8")

        except OSError:
            raise ToolError(
                f"Document '{path.name}' is unavailable."
            ) from None

        chunks = chunk_text(text)

        for chunk_id, chunk in enumerate(chunks):

            documents.append({
                "source": path.name,
                "chunk_id": chunk_id,
                "text": chunk
            })

    if not documents:
        raise ToolError("No searchable documents found.")

    return documents


def semantic_search(
    query: str,
    top_k: int = 3,
    policies_only: bool = False
) -> list[dict]:
    """Retrieve relevant passages using cosine similarity."""

    query = query.strip()

    if not query:
        raise ToolError("Search query cannot be empty.")

    if not 1 <= top_k <= 10:
        raise ToolError("top_k must be between 1 and 10.")

    documents = load_documents(policies_only)

    texts = [
        document["text"]
        for document in documents
    ]

    document_embeddings = embed_texts(texts)

    query_embedding = embed_texts([query])

    # Normalize vectors for cosine similarity.
    faiss.normalize_L2(document_embeddings)
    faiss.normalize_L2(query_embedding)

    dimension = document_embeddings.shape[1]

    index = faiss.IndexFlatIP(dimension)

    index.add(document_embeddings)

    k = min(top_k, len(documents))

    scores, indices = index.search(
        query_embedding,
        k
    )

    results = []

    for score, index_id in zip(scores[0], indices[0]):

        if index_id < 0:
            continue

        document = documents[index_id]

        results.append({
            "source": document["source"],
            "chunk_id": document["chunk_id"],
            "text": document["text"],
            "similarity_score": round(float(score), 4)
        })

    return results


# ======================================
# MCP TOOLS
# ======================================

@mcp.tool()
def search_company_documents(
    query: str,
    top_k: Annotated[int, Field(ge=1, le=10)] = 3
) -> list[dict]:
    """Search all internal company documents for relevant
    passages using semantic similarity.
    """

    return semantic_search(
        query=query,
        top_k=top_k,
        policies_only=False
    )


@mcp.tool()
def search_company_policies(
    query: str,
    top_k: Annotated[int, Field(ge=1, le=10)] = 3
) -> list[dict]:
    """Search only official company policy documents,
    including expense reimbursement and employee leave.
    """

    return semantic_search(
        query=query,
        top_k=top_k,
        policies_only=True
    )


@mcp.tool()
def retrieve_document(filename: str) -> dict:
    """Retrieve the full contents of an approved document
    using its exact filename.
    """

    approved_documents = {
        path.name: path
        for path in DOCUMENTS_PATH.glob("*.txt")
    }

    if filename not in approved_documents:
        raise ToolError(
            "Requested document was not found."
        )

    path = approved_documents[filename]

    try:
        text = path.read_text(encoding="utf-8")

    except OSError:
        raise ToolError(
            "Requested document is unavailable."
        ) from None

    return {
        "source": filename,
        "text": text
    }


if __name__ == "__main__":
    mcp.run()
