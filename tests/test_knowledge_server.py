import numpy as np
import pytest

from mcp_servers import knowledge_server
from mcp.server.mcpserver.exceptions import ToolError


@pytest.fixture
def sample_documents(tmp_path, monkeypatch):

    (tmp_path / "expense_policy.txt").write_text(
        "Employees may request expense reimbursement."
    )

    (tmp_path / "leave_policy.txt").write_text(
        "Employees receive 20 days of vacation leave."
    )

    (tmp_path / "onboarding_guide.txt").write_text(
        "New employees must complete security training."
    )

    monkeypatch.setattr(
        knowledge_server,
        "DOCUMENTS_PATH",
        tmp_path
    )

    return tmp_path


@pytest.fixture
def mock_embeddings(monkeypatch):
    """Replace the real embedding model during testing."""

    def fake_embed_texts(texts):

        vectors = []

        for text in texts:

            text = text.lower()

            if "expense" in text or "reimbursement" in text:
                vectors.append([1.0, 0.0, 0.0])

            elif "vacation" in text or "leave" in text:
                vectors.append([0.0, 1.0, 0.0])

            else:
                vectors.append([0.0, 0.0, 1.0])

        return np.array(
            vectors,
            dtype=np.float32
        )

    monkeypatch.setattr(
        knowledge_server,
        "embed_texts",
        fake_embed_texts
    )


def test_chunk_text():

    chunks = knowledge_server.chunk_text(
        "abcdefghij",
        chunk_size=6,
        overlap=2
    )

    assert chunks == [
        "abcdef",
        "efghij"
    ]


def test_load_documents(sample_documents):

    result = knowledge_server.load_documents()

    assert len(result) == 3


def test_retrieve_document(sample_documents):

    result = knowledge_server.retrieve_document(
        "expense_policy.txt"
    )

    assert result["source"] == "expense_policy.txt"
    assert "reimbursement" in result["text"]


def test_semantic_search(
    sample_documents,
    mock_embeddings
):

    result = knowledge_server.search_company_documents(
        "How do I request reimbursement?",
        top_k=1
    )

    assert len(result) == 1
    assert result[0]["source"] == "expense_policy.txt"


def test_policy_search(
    sample_documents,
    mock_embeddings
):

    result = knowledge_server.search_company_policies(
        "security training",
        top_k=3
    )

    assert len(result) == 2

    assert all(
        item["source"].endswith("_policy.txt")
        for item in result
    )


def test_invalid_document(sample_documents):

    with pytest.raises(ToolError):

        knowledge_server.retrieve_document(
            "nonexistent.txt"
        )


def test_empty_query(sample_documents):

    with pytest.raises(ToolError):

        knowledge_server.search_company_documents(
            ""
        )
