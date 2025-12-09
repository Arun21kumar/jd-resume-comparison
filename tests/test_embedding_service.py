"""
Test suite for embedding service
"""

import pytest
import numpy as np
from src.embedding_service import EmbeddingService


@pytest.fixture
def embedding_service():
    # Use smaller model for faster testing
    return EmbeddingService(model_name='sentence-transformers/all-MiniLM-L6-v2')


def test_get_embedding(embedding_service):
    """Test single embedding generation"""
    text = "Python developer with 5 years of experience"
    embedding = embedding_service.get_embedding(text)

    assert isinstance(embedding, np.ndarray)
    assert len(embedding.shape) == 1
    assert embedding.shape[0] > 0


def test_get_embedding_empty_text(embedding_service):
    """Test embedding for empty text"""
    embedding = embedding_service.get_embedding("")

    assert isinstance(embedding, np.ndarray)
    assert np.allclose(embedding, 0)


def test_get_embeddings_batch(embedding_service):
    """Test batch embedding generation"""
    texts = [
        "Python developer",
        "Java programmer",
        "Machine learning engineer"
    ]

    embeddings = embedding_service.get_embeddings(texts)

    assert isinstance(embeddings, np.ndarray)
    assert embeddings.shape[0] == 3
    assert embeddings.shape[1] > 0


def test_compare_embeddings(embedding_service):
    """Test embedding comparison"""
    emb1 = embedding_service.get_embedding("Python developer")
    emb2 = embedding_service.get_embedding("Python programmer")

    similarity = embedding_service.compare_embeddings(emb1, emb2)

    assert isinstance(similarity, float)
    assert 0.0 <= similarity <= 1.0


def test_compute_text_similarity_same(embedding_service):
    """Test similarity of identical texts"""
    text = "Backend engineer with Django experience"
    similarity = embedding_service.compute_text_similarity(text, text)

    assert similarity > 0.99  # Should be very close to 1


def test_compute_text_similarity_similar(embedding_service):
    """Test similarity of similar texts"""
    text1 = "Python backend developer"
    text2 = "Backend engineer with Python"

    similarity = embedding_service.compute_text_similarity(text1, text2)

    assert similarity > 0.6  # Should be reasonably similar


def test_compute_text_similarity_different(embedding_service):
    """Test similarity of different texts"""
    text1 = "Python backend developer"
    text2 = "Graphic designer"

    similarity = embedding_service.compute_text_similarity(text1, text2)

    assert similarity < 0.5  # Should be low


def test_compute_list_similarity(embedding_service):
    """Test list similarity computation"""
    list1 = ["Python", "Django", "PostgreSQL"]
    list2 = ["Python", "Flask", "MySQL"]

    similarity = embedding_service.compute_list_similarity(list1, list2)

    assert isinstance(similarity, float)
    assert 0.0 <= similarity <= 1.0
    assert similarity > 0.5  # Should have some overlap


def test_compute_list_similarity_empty(embedding_service):
    """Test list similarity with empty lists"""
    list1 = ["Python", "Django"]
    list2 = []

    similarity = embedding_service.compute_list_similarity(list1, list2)

    assert similarity == 0.0


def test_compute_list_to_text_similarity(embedding_service):
    """Test list to text similarity"""
    item_list = ["Python", "Django", "REST API"]
    text = "Backend development with Python and Django"

    similarity = embedding_service.compute_list_to_text_similarity(item_list, text)

    assert isinstance(similarity, float)
    assert 0.0 <= similarity <= 1.0


def test_semantic_search(embedding_service):
    """Test semantic search functionality"""
    query = "Python developer"
    corpus = [
        "Backend engineer with Python",
        "Frontend React developer",
        "Data scientist",
        "Python programmer"
    ]

    results = embedding_service.semantic_search(query, corpus, top_k=2)

    assert len(results) == 2
    assert all(isinstance(r, tuple) for r in results)
    assert all(len(r) == 2 for r in results)

    # First result should be most similar
    assert results[0][1] >= results[1][1]


def test_embedding_normalization(embedding_service):
    """Test that embeddings are normalized"""
    text = "Test text for normalization"
    embedding = embedding_service.get_embedding(text)

    # L2 norm should be close to 1 for normalized vectors
    norm = np.linalg.norm(embedding)
    assert abs(norm - 1.0) < 0.01


def test_synonym_understanding(embedding_service):
    """Test that model understands synonyms"""
    text1 = "software engineer"
    text2 = "software developer"

    similarity = embedding_service.compute_text_similarity(text1, text2)

    # Synonyms should have high similarity
    assert similarity > 0.7

