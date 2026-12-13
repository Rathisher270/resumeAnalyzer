import logging
import os
from typing import Dict
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

logger = logging.getLogger(__name__)

_EMBEDDER = None
_EMBEDDER_FAILED = False


def _get_embedder(model_name: str):
    global _EMBEDDER, _EMBEDDER_FAILED
    if _EMBEDDER is not None:
        return _EMBEDDER
    if _EMBEDDER_FAILED:
        return None
    try:
        from sentence_transformers import SentenceTransformer

        _EMBEDDER = SentenceTransformer(model_name)
        return _EMBEDDER
    except Exception as exc:
        logger.warning("SentenceTransformer unavailable, falling back to TF-IDF: %s", exc)
        _EMBEDDER_FAILED = True
        return None


def _compute_tfidf_similarity(text_a: str, text_b: str) -> float:
    vectorizer = TfidfVectorizer(
        stop_words="english",
        ngram_range=(1, 2),
        min_df=1,
        max_features=5000,
    )
    matrix = vectorizer.fit_transform([text_a, text_b])
    sim = float(cosine_similarity(matrix[0:1], matrix[1:2])[0][0])
    return max(0.0, min(1.0, sim))


def _calibrate_cosine_to_percent(raw_cosine: float, method: str) -> float:
    """Map raw cosine similarity onto a meaningful 0-100 percentage scale."""
    if method == "sentence_transformers":
        # Typical MiniLM resume-vs-JD cosine ranges from ~0.18 (unrelated) to ~0.78 (strong)
        scaled = ((raw_cosine - 0.15) / (0.78 - 0.15)) * 100.0
    else:
        # TF-IDF cosine between resume and JD typically ranges from ~0.03 to ~0.36
        scaled = ((raw_cosine - 0.03) / (0.36 - 0.03)) * 100.0
    return round(max(0.0, min(100.0, scaled)), 1)


def compute_semantic_similarity(
    resume_text: str,
    jd_text: str,
    model_name: str | None = None,
    use_transformer: bool = True,
) -> Dict:
    """Compute semantic similarity using Sentence Transformers + Scikit-learn TF-IDF."""
    if not resume_text.strip() or not jd_text.strip():
        return {
            "score": 0.0,
            "raw_cosine": 0.0,
            "tfidf_cosine": 0.0,
            "method": "none",
        }

    tfidf_cos = _compute_tfidf_similarity(resume_text, jd_text)
    selected_model = model_name or os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")

    if use_transformer:
        embedder = _get_embedder(selected_model)
        if embedder is not None:
            try:
                # Truncate cleanly to avoid exceeding token limits on very long docs
                res_snippet = " ".join(resume_text.split()[:600])
                jd_snippet = " ".join(jd_text.split()[:600])
                embeddings = embedder.encode([res_snippet, jd_snippet], normalize_embeddings=True)
                dense_cos = float(np.dot(embeddings[0], embeddings[1]))
                dense_cos = max(0.0, min(1.0, dense_cos))
                dense_pct = _calibrate_cosine_to_percent(dense_cos, "sentence_transformers")
                tfidf_pct = _calibrate_cosine_to_percent(tfidf_cos, "tfidf")
                # Blend 75% Sentence Transformer semantic meaning + 25% TF-IDF lexical alignment
                blended = round(max(0.0, min(100.0, 0.75 * dense_pct + 0.25 * tfidf_pct)), 1)
                return {
                    "score": blended,
                    "raw_cosine": round(dense_cos, 4),
                    "tfidf_cosine": round(tfidf_cos, 4),
                    "method": "sentence_transformers",
                    "model": selected_model,
                }
            except Exception as exc:
                logger.warning("Embedding inference failed, using TF-IDF fallback: %s", exc)

    tfidf_pct = _calibrate_cosine_to_percent(tfidf_cos, "tfidf")
    return {
        "score": tfidf_pct,
        "raw_cosine": round(tfidf_cos, 4),
        "tfidf_cosine": round(tfidf_cos, 4),
        "method": "tfidf_sklearn",
        "model": "TfidfVectorizer(ngram_range=(1,2))",
    }
