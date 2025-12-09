"""
Embedding Service Module
Generates semantic embeddings using transformer models
"""

import numpy as np
from typing import List, Union
from sentence_transformers import SentenceTransformer
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class EmbeddingService:
    """
    Generates semantic embeddings using transformer models
    Supports: all-mpnet-base-v2, bge-large-en, instructor-xl
    """

    def __init__(self, model_name: str = 'sentence-transformers/all-MiniLM-L6-v2'):
        """
        Initialize the embedding model

        Args:
            model_name: Name of the sentence-transformer model
        """
        logger.info(f"Loading embedding model: {model_name}")
        self.model_name = model_name
        self.model = SentenceTransformer(model_name)
        logger.info("Model loaded successfully")

    def get_embedding(self, text: str) -> np.ndarray:
        """
        Generate normalized embedding for a single text

        Args:
            text: Input text

        Returns:
            Normalized embedding vector
        """
        if not text or not text.strip():
            # Return zero vector for empty text
            return np.zeros(self.model.get_sentence_embedding_dimension())

        # Generate embedding
        embedding = self.model.encode(text, normalize_embeddings=True)
        return embedding

    def get_embeddings(self, texts: List[str]) -> np.ndarray:
        """
        Generate normalized embeddings for multiple texts (batched)

        Args:
            texts: List of input texts

        Returns:
            Array of normalized embedding vectors
        """
        if not texts:
            return np.array([])

        # Filter out empty texts
        valid_texts = [text if text and text.strip() else " " for text in texts]

        # Generate embeddings in batch
        embeddings = self.model.encode(
            valid_texts,
            batch_size=32,
            normalize_embeddings=True,
            show_progress_bar=False
        )
        return embeddings

    def compare_embeddings(self, vec1: np.ndarray, vec2: np.ndarray) -> float:
        """
        Compute cosine similarity between two embeddings

        Args:
            vec1: First embedding vector
            vec2: Second embedding vector

        Returns:
            Similarity score between 0 and 1
        """
        # Since embeddings are normalized, dot product = cosine similarity
        similarity = np.dot(vec1, vec2)

        # Ensure the result is in [0, 1] range
        # Cosine similarity is in [-1, 1], but with normalized embeddings from
        # sentence transformers, it's typically in [0, 1]
        similarity = max(0.0, min(1.0, similarity))

        return float(similarity)

    def compute_text_similarity(self, text1: str, text2: str) -> float:
        """
        Compute semantic similarity between two texts

        Args:
            text1: First text
            text2: Second text

        Returns:
            Similarity score between 0 and 1
        """
        emb1 = self.get_embedding(text1)
        emb2 = self.get_embedding(text2)
        return self.compare_embeddings(emb1, emb2)

    def compute_list_similarity(self, list1: List[str], list2: List[str]) -> float:
        """
        Compute semantic similarity between two lists of items
        Uses maximum bipartite matching approach

        Args:
            list1: First list of items
            list2: Second list of items

        Returns:
            Average similarity score between 0 and 1
        """
        if not list1 or not list2:
            return 0.0

        # Get embeddings for all items
        emb1 = self.get_embeddings(list1)
        emb2 = self.get_embeddings(list2)

        # Compute similarity matrix
        similarity_matrix = np.dot(emb1, emb2.T)

        # For each item in list1, find best match in list2
        max_similarities_1 = similarity_matrix.max(axis=1)

        # For each item in list2, find best match in list1
        max_similarities_2 = similarity_matrix.max(axis=0)

        # Average of both directions
        score = (max_similarities_1.mean() + max_similarities_2.mean()) / 2.0

        return float(max(0.0, min(1.0, score)))

    def compute_list_to_text_similarity(self, item_list: List[str], text: str) -> float:
        """
        Compute similarity between a list of items and a text

        Args:
            item_list: List of items
            text: Reference text

        Returns:
            Similarity score between 0 and 1
        """
        if not item_list or not text:
            return 0.0

        # Combine list items into a single text
        combined_text = " ".join(item_list)

        return self.compute_text_similarity(combined_text, text)

    def semantic_search(
        self,
        query: str,
        corpus: List[str],
        top_k: int = 5
    ) -> List[tuple]:
        """
        Find most similar texts in corpus to query

        Args:
            query: Query text
            corpus: List of texts to search
            top_k: Number of top results to return

        Returns:
            List of (index, similarity_score) tuples
        """
        if not corpus:
            return []

        query_emb = self.get_embedding(query)
        corpus_emb = self.get_embeddings(corpus)

        # Compute similarities
        similarities = np.dot(corpus_emb, query_emb)

        # Get top-k indices
        top_indices = np.argsort(similarities)[::-1][:top_k]

        results = [(int(idx), float(similarities[idx])) for idx in top_indices]
        return results

