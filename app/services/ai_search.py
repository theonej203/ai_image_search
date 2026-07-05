import json
import os
import re
from pathlib import Path

import requests
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent.parent
CATALOG_PATH = BASE_DIR / "app" / "data" / "sample_images.json"


def load_catalog():
    with CATALOG_PATH.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def tokenize(text: str):
    return re.findall(r"[a-z0-9]+", text.lower())


def score_match(query: str, item: dict) -> int:
    query_tokens = set(tokenize(query))
    if not query_tokens:
        return 0

    item_text = " ".join([item.get("title", ""), item.get("description", ""), " ".join(item.get("tags", []))]).lower()
    item_tokens = set(tokenize(item_text))

    score = 0
    for token in query_tokens:
        if token in item_tokens:
            score += 2
        if token in item.get("title", "").lower():
            score += 2
        if token in item.get("description", "").lower():
            score += 1

    return score


def get_ai_tags(query: str):
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return []

    try:
        response = requests.post(
            "https://api.openai.com/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            json={
                "model": "gpt-4o-mini",
                "messages": [
                    {
                        "role": "system",
                        "content": "You are a helpful image-search assistant. Return a short comma-separated list of search tags for the user's request.",
                    },
                    {
                        "role": "user",
                        "content": f"Extract a short list of tags from this image search request: {query}",
                    },
                ],
                "temperature": 0,
            },
            timeout=8,
        )
        response.raise_for_status()
        content = response.json()["choices"][0]["message"]["content"]
        return [item.strip().lower() for item in content.split(",") if item.strip()]
    except Exception:
        return []


def search_images(query: str, limit: int = 4):
    catalog = load_catalog()
    ai_tags = get_ai_tags(query)

    scored = []
    for item in catalog:
        score = score_match(query, item)
        for tag in ai_tags:
            if tag in " ".join(item.get("tags", [])).lower() or tag in item.get("description", "").lower():
                score += 3

        scored.append({**item, "score": score})

    scored.sort(key=lambda entry: entry["score"], reverse=True)
    return scored[:limit]
