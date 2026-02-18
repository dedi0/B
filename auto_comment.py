#!/usr/bin/env python3
"""Generate an automatic comment for an x.com post URL.

Rules:
- If the post text is Indonesian, generate Indonesian comment.
- If the post text is English, generate English comment.
- Comment length is always between 8 and 15 words.
"""

from __future__ import annotations

import argparse
import html
import random
import re
import sys
from typing import List

import json
from urllib.parse import urlencode
from urllib.request import urlopen

ENGLISH_TEMPLATES = [
    "Great perspective in this post, thanks for sharing such clear insights.",
    "Really useful point here, this helps explain the topic very well.",
    "I like how this is written, simple, direct, and genuinely informative.",
    "This is a strong take, and the explanation feels practical and balanced.",
    "Excellent post, your message is concise and easy to understand quickly.",
]

INDONESIAN_TEMPLATES = [
    "Sudut pandangnya bagus sekali, penjelasannya jelas dan mudah dipahami semua orang.",
    "Postingannya sangat membantu, isinya ringkas tapi tetap padat dan informatif.",
    "Setuju dengan poin ini, penyampaiannya rapi dan enak dibaca sampai selesai.",
    "Wah menarik banget, penjelasannya relevan dan terasa dekat dengan kondisi sekarang.",
    "Kontennya keren, bahasanya sederhana namun tetap memberi insight yang bermanfaat.",
]

ID_MARKERS = {
    "yang",
    "dan",
    "dengan",
    "untuk",
    "ini",
    "itu",
    "pada",
    "dari",
    "tidak",
    "lebih",
    "sangat",
    "karena",
    "sudah",
    "atau",
    "juga",
}

EN_MARKERS = {
    "the",
    "and",
    "with",
    "this",
    "that",
    "from",
    "for",
    "not",
    "more",
    "very",
    "because",
    "already",
    "also",
    "about",
    "your",
}


TAG_RE = re.compile(r"<[^>]+>")


def normalize_words(text: str) -> List[str]:
    clean = re.sub(r"[^\w\s]", " ", text.lower())
    return [w for w in clean.split() if w]


def detect_language(text: str) -> str:
    words = normalize_words(text)
    if not words:
        return "en"

    id_score = sum(1 for w in words if w in ID_MARKERS)
    en_score = sum(1 for w in words if w in EN_MARKERS)

    if id_score > en_score:
        return "id"
    return "en"


def ensure_word_limit(sentence: str, minimum: int = 8, maximum: int = 15) -> str:
    words = sentence.split()
    if len(words) < minimum:
        words.extend(["today"] * (minimum - len(words)))
    return " ".join(words[:maximum])


def clean_html_text(html_text: str) -> str:
    no_tags = TAG_RE.sub(" ", html_text)
    return re.sub(r"\s+", " ", html.unescape(no_tags)).strip()


def fetch_post_text(url: str) -> str:
    endpoint = "https://publish.twitter.com/oembed"
    query = urlencode({"url": url, "omit_script": "true"})
    with urlopen(f"{endpoint}?{query}", timeout=15) as response:  # nosec B310
        payload = json.loads(response.read().decode("utf-8"))
    html_block = payload.get("html", "")
    text = clean_html_text(html_block)

    # Remove trailing author/source segment commonly found after an em dash.
    if "—" in text:
        text = text.split("—", 1)[0].strip()

    return text


def generate_comment(post_text: str) -> str:
    language = detect_language(post_text)
    if language == "id":
        return ensure_word_limit(random.choice(INDONESIAN_TEMPLATES))
    return ensure_word_limit(random.choice(ENGLISH_TEMPLATES))


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Generate automatic comment from x.com post link."
    )
    parser.add_argument("url", help="x.com post URL")
    parser.add_argument(
        "--text",
        help="Optional post text override. Useful when URL cannot be fetched.",
    )
    args = parser.parse_args()

    try:
        post_text = args.text or fetch_post_text(args.url)
    except Exception as exc:  # noqa: BLE001
        print(
            f"Failed to fetch post text from URL: {exc}\n"
            "Tip: pass --text to generate comment from known post content.",
            file=sys.stderr,
        )
        return 1

    comment = generate_comment(post_text)
    print(comment)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
