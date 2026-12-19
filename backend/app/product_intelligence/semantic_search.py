from __future__ import annotations

import difflib
import threading
from typing import Any, Dict, Iterable, List, Optional

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


class SemanticProductSearch:
    def __init__(
        self,
        products: Iterable[Dict[str, Any]],
        model_name: str = "sentence-transformers/all-MiniLM-L6-v2",
    ) -> None:
        self.model_name = model_name
        self.products = [dict(product) for product in products]
        self._lock = threading.Lock()
        self._model = None
        self._model_status = "not_loaded"
        self._vectorizer: Optional[TfidfVectorizer] = None
        self._product_matrix = None
        self._faiss_index = None
        self._faiss_status = "not_loaded"
        self._id_map: List[str] = []
        self.rebuild()

    def _product_text(self, product: Dict[str, Any]) -> str:
        tags = " ".join(str(tag) for tag in product.get("tags", []))
        return " ".join(
            str(product.get(field, "") or "")
            for field in ("name", "brand", "category", "description")
        ) + " " + tags

    def _try_load_model(self) -> None:
        if self._model_status != "not_loaded":
            return
        try:
            from sentence_transformers import SentenceTransformer

            self._model = SentenceTransformer(self.model_name)
            self._model_status = "loaded"
        except Exception as exc:
            self._model = None
            self._model_status = f"fallback:{type(exc).__name__}"

    def rebuild(self) -> None:
        with self._lock:
            texts = [self._product_text(product) for product in self.products]
            self._id_map = [
                str(product.get("id", f"position-{index}"))
                for index, product in enumerate(self.products)
            ]

            if not texts:
                self._vectorizer = None
                self._product_matrix = None
                self._faiss_index = None
                self._faiss_status = "empty"
                return

            self._vectorizer = TfidfVectorizer(ngram_range=(1, 2), stop_words="english")
            self._product_matrix = self._vectorizer.fit_transform(texts)
            self._try_load_model()

            if self._model is not None:
                try:
                    embeddings = self._model.encode(
                        texts,
                        normalize_embeddings=True,
                        convert_to_numpy=True,
                        show_progress_bar=False,
                    )
                    try:
                        import faiss

                        vectors = np.asarray(embeddings, dtype=np.float32)
                        self._faiss_index = faiss.IndexFlatIP(vectors.shape[1])
                        self._faiss_index.add(vectors)
                        self._faiss_status = "implemented"
                    except Exception:
                        self._faiss_index = embeddings
                        self._faiss_status = "numpy_fallback"
                except Exception:
                    self._model = None
                    self._model_status = "fallback:embedding_error"
                    self._faiss_index = None
                    self._faiss_status = "numpy_fallback"

    def rebuild_if_changed(self, products: Iterable[Dict[str, Any]]) -> None:
        new_products = [dict(product) for product in products]
        fingerprint = [(str(p.get("id")), self._product_text(p)) for p in new_products]
        old_fingerprint = [(str(p.get("id")), self._product_text(p)) for p in self.products]
        if fingerprint != old_fingerprint:
            self.products = new_products
            self.rebuild()

    def _lexical_score(self, query: str, product: Dict[str, Any]) -> float:
        target = self._product_text(product).lower()
        query_lower = query.lower().strip()
        if not query_lower:
            return 0.0
        direct = difflib.SequenceMatcher(None, query_lower, target).ratio()
        query_tokens = set(query_lower.split())
        target_tokens = set(target.split())
        if not query_tokens:
            token_ratio = 0.0
        else:
            token_ratio = len(query_tokens & target_tokens) / len(query_tokens)
        return min(1.0, max(direct, token_ratio))

    def _category_score(self, query: str, product: Dict[str, Any]) -> float:
        category = str(product.get("category", "") or "").lower()
        brand = str(product.get("brand", "") or "").lower()
        query_lower = query.lower()
        score = 0.0
        if category and category in query_lower:
            score = 1.0
        if brand and brand in query_lower:
            score = max(score, 0.8)
        return score

    def _category_allowed(
        self, product: Dict[str, Any], allowed_categories: Optional[set[str]]
    ) -> bool:
        """Hard category constraint: incompatible products are never eligible.

        Semantic similarity alone must never override an incompatible
        product category.
        """
        if allowed_categories is None:
            return True
        product_category = str(product.get("category", "") or "").lower()
        return product_category in allowed_categories

    def search(
        self,
        query: str,
        top_k: int = 5,
        allowed_categories: Optional[set[str]] = None,
    ) -> List[Dict[str, Any]]:
        query = str(query or "").strip()
        top_k = max(1, min(top_k, 50))
        if not query or not self.products:
            return []

        if self._model is not None:
            try:
                query_embedding = self._model.encode(
                    [query],
                    normalize_embeddings=True,
                    convert_to_numpy=True,
                    show_progress_bar=False,
                )[0]
            except Exception:
                query_embedding = None
        else:
            query_embedding = None

        semantic_scores: np.ndarray
        if query_embedding is not None:
            if self._faiss_status == "implemented" and self._faiss_index is not None:
                try:
                    import faiss

                    vector = np.asarray([query_embedding], dtype=np.float32)
                    scores, positions = self._faiss_index.search(vector, min(top_k * 3, len(self.products)))
                    by_position = {int(position): float(score) for position, score in zip(positions[0], scores[0]) if position >= 0}
                    semantic_scores = np.array(
                        [by_position.get(index, 0.0) for index in range(len(self.products))],
                        dtype=float,
                    )
                except Exception:
                    semantic_scores = np.zeros(len(self.products))
            elif isinstance(self._faiss_index, np.ndarray):
                semantic_scores = np.asarray(
                    [float(np.dot(query_embedding, vector)) for vector in self._faiss_index],
                    dtype=float,
                )
            else:
                semantic_scores = np.zeros(len(self.products))
        else:
            semantic_scores = np.zeros(len(self.products))

        if np.max(semantic_scores) <= 0.0 and self._vectorizer is not None:
            query_vector = self._vectorizer.transform([query])
            semantic_scores = cosine_similarity(query_vector, self._product_matrix).flatten()

        ranked: List[Dict[str, Any]] = []
        for index, product in enumerate(self.products):
            # Hard category constraint: reject incompatible categories even
            # when semantic similarity is high.
            if not self._category_allowed(product, allowed_categories):
                continue
            semantic = float(np.clip((semantic_scores[index] + 1.0) / 2.0, 0.0, 1.0))
            lexical = self._lexical_score(query, product)
            category = self._category_score(query, product)
            ranking = 0.60 * semantic + 0.25 * lexical + 0.15 * category

            if semantic >= 0.5:
                match_type = "Semantic and catalog match"
            elif lexical >= 0.35:
                match_type = "Lexical catalog match"
            elif category >= 0.8:
                match_type = "Category or brand match"
            else:
                match_type = "Low-confidence catalog match"

            explanation = (
                f"{match_type}; semantic={semantic:.2f}, "
                f"lexical={lexical:.2f}, category={category:.2f}"
            )
            ranked.append({
                "product": product,
                "similarity": round(semantic, 4),
                "lexical_score": round(lexical, 4),
                "category_score": round(category, 4),
                "ranking_score": round(ranking, 4),
                "match_explanation": explanation,
                "matching_method": "sentence-transformers+faiss" if self._faiss_status == "implemented" else (
                    "sentence-transformers+numpy" if self._faiss_status == "numpy_fallback"
                    else "tfidf+lexical"
                ),
            })

        ranked.sort(key=lambda item: item["ranking_score"], reverse=True)
        return ranked[:top_k]


_SHARED_SEARCH: Optional[SemanticProductSearch] = None
_SHARED_LOCK = threading.Lock()


def get_shared_semantic_search(products: Iterable[Dict[str, Any]]) -> SemanticProductSearch:
    global _SHARED_SEARCH
    with _SHARED_LOCK:
        if _SHARED_SEARCH is None:
            _SHARED_SEARCH = SemanticProductSearch(products)
        else:
            _SHARED_SEARCH.rebuild_if_changed(products)
        return _SHARED_SEARCH

