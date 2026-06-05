import time
from typing import Dict, List

import nltk
import requests
from bs4 import BeautifulSoup
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def _ensure_nltk_resources() -> None:
    try:
        nltk.data.find("tokenizers/punkt")
    except LookupError:
        nltk.download("punkt", quiet=True)


def _sample_sentences(sentences: List[str]) -> List[str]:
    return [sentence.strip() for index, sentence in enumerate(sentences) if sentence.strip() and index % 5 == 0]


def _fetch_snippets(query: str) -> List[str]:
    url = f"https://html.duckduckgo.com/html/?q={requests.utils.quote(query)}"
    response = requests.get(
        url,
        timeout=20,
        headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"},
    )
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")

    snippets: List[str] = []
    for node in soup.select(".result__snippet"):
        snippet_text = node.get_text(" ", strip=True)
        if snippet_text:
            snippets.append(snippet_text)

    if not snippets:
        for node in soup.select(".result__body, .result"):
            snippet_text = node.get_text(" ", strip=True)
            if snippet_text:
                snippets.append(snippet_text)

    return snippets


def _similarity(source_text: str, comparison_texts: List[str]) -> float:
    documents = [source_text] + comparison_texts
    vectorizer = TfidfVectorizer(stop_words="english")
    matrix = vectorizer.fit_transform(documents)
    scores = cosine_similarity(matrix[0:1], matrix[1:]).flatten()
    return float(scores.max()) if scores.size else 0.0


def check_plagiarism(document_text: str) -> dict:
    _ensure_nltk_resources()
    sentences = nltk.sent_tokenize(document_text or "")
    sampled_sentences = _sample_sentences(sentences)

    total_sampled = len(sampled_sentences)
    flagged_sources: List[Dict[str, object]] = []

    for sentence in sampled_sentences:
        snippets = _fetch_snippets(sentence)
        if snippets:
            score = _similarity(sentence, snippets)
            if score > 0.75:
                flagged_sources.append(
                    {
                        "sentence": sentence,
                        "similarity": score,
                        "sources": snippets[:5],
                    }
                )
        time.sleep(2)

    plagiarism_percentage = (len(flagged_sources) / total_sampled * 100.0) if total_sampled else 0.0
    return {
        "plagiarism_percentage": plagiarism_percentage,
        "flagged_sources": flagged_sources,
    }