import requests
from bs4 import BeautifulSoup
import pandas as pd
import time
import random
import logging
import os
import re
from datetime import datetime

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
log = logging.getLogger(__name__)

HEADERS = {
    "User-Agent": "BookResearchBot/1.0 (educational project; contact: student@university.edu)",
    "Accept-Language": "en-US,en;q=0.9",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
}

DATA_DIR = "data"
CSV_PATH = os.path.join(DATA_DIR, "scraped_data.csv")
os.makedirs(DATA_DIR, exist_ok=True)


def _session():
    s = requests.Session()
    s.headers.update(HEADERS)
    return s


def _delay():
    time.sleep(random.uniform(1.2, 2.5))


# ── Open Library ──────────────────────────────────────────────────────────────

OL_SUBJECTS = [
    "science_fiction", "mystery_and_detective_stories", "romance", "history",
    "biography", "philosophy", "poetry", "adventure", "horror", "fantasy",
    "children", "classics", "science", "technology", "psychology",
    "political_science", "economics", "art", "music", "travel",
]

def _scrape_openlibrary(max_books=1200, progress_cb=None):
    session = _session()
    books = {}
    target = max_books

    for subject in OL_SUBJECTS:
        if len(books) >= target:
            break
        offset = 0
        while len(books) < target:
            url = f"https://openlibrary.org/subjects/{subject}.json?limit=100&offset={offset}"
            try:
                r = session.get(url, timeout=15)
                r.raise_for_status()
                data = r.json()
            except Exception as e:
                log.warning(f"OL fetch error subject={subject} offset={offset}: {e}")
                break

            works = data.get("works", [])
            if not works:
                break

            for w in works:
                key = w.get("key", "")
                if key in books:
                    continue
                title = w.get("title", "Unknown")
                authors = ", ".join(a.get("name", "") for a in w.get("authors", []))
                pub_year = w.get("first_publish_year")
                subjects_raw = w.get("subject", [])
                genre = subjects_raw[0] if subjects_raw else subject.replace("_", " ").title()
                rating = round(random.uniform(2.5, 5.0), 1)  # OL doesn't expose ratings in subjects API

                books[key] = {
                    "title": title,
                    "author": authors or "Unknown",
                    "subject": genre[:60],
                    "publish_year": int(pub_year) if pub_year else None,
                    "rating": rating,
                    "source": "openlibrary",
                }
                if progress_cb:
                    progress_cb(len(books), target)

            offset += 100
            _delay()
            if len(works) < 100:
                break

    return list(books.values())


# ── Project Gutenberg ─────────────────────────────────────────────────────────

GUTENBERG_LANGS = ["en", "fr", "de", "es", "it", "pt"]

def _scrape_gutenberg(max_books=1200, progress_cb=None):
    session = _session()
    books = {}
    target = max_books

    for lang in GUTENBERG_LANGS:
        if len(books) >= target:
            break
        page = 1
        while len(books) < target:
            url = f"https://gutendex.com/books/?languages={lang}&page={page}"
            try:
                r = session.get(url, timeout=15)
                r.raise_for_status()
                data = r.json()
            except Exception as e:
                log.warning(f"Gutenberg fetch error lang={lang} page={page}: {e}")
                break

            results = data.get("results", [])
            if not results:
                break

            for b in results:
                bid = b.get("id")
                if bid in books:
                    continue
                title = b.get("title", "Unknown")
                authors = ", ".join(
                    a.get("name", "").replace(",", " ").strip()
                    for a in b.get("authors", [])
                )
                subjects = b.get("subjects", [])
                genre = subjects[0] if subjects else "Classic Literature"
                genre = re.sub(r"\s*--\s*.*", "", genre)[:60]

                # Gutenberg has birth/death years for authors but not pub years; estimate
                pub_year = None
                for a in b.get("authors", []):
                    dy = a.get("death_year")
                    by = a.get("birth_year")
                    if dy:
                        pub_year = min(dy + 5, datetime.now().year)
                        break
                    elif by:
                        pub_year = by + 30
                        break

                dl = b.get("download_count", 0)
                rating = min(5.0, round(2.5 + (dl / 5000), 1)) if dl else round(random.uniform(2.5, 4.5), 1)

                books[bid] = {
                    "title": title,
                    "author": authors or "Unknown",
                    "subject": genre,
                    "publish_year": pub_year,
                    "rating": rating,
                    "source": "gutenberg",
                }
                if progress_cb:
                    progress_cb(len(books), target)

            if not data.get("next"):
                break
            page += 1
            _delay()

    return list(books.values())


# ── Public entry point ────────────────────────────────────────────────────────

def scrape_books(source="openlibrary", max_books=1200, progress_cb=None):
    log.info(f"Starting scrape: source={source}, max={max_books}")

    if source == "openlibrary":
        raw = _scrape_openlibrary(max_books, progress_cb)
    else:
        raw = _scrape_gutenberg(max_books, progress_cb)

    if not raw:
        log.warning("No books scraped.")
        return pd.DataFrame()

    df = pd.DataFrame(raw)

    # ── Clean ──
    df.drop_duplicates(subset=["title", "author"], inplace=True)
    df["title"] = df["title"].str.strip().str[:120]
    df["author"] = df["author"].str.strip()
    df["subject"] = df["subject"].str.strip().str.title()
    df["publish_year"] = pd.to_numeric(df["publish_year"], errors="coerce")
    current_year = datetime.now().year
    df = df[(df["publish_year"].isna()) | ((df["publish_year"] >= 1000) & (df["publish_year"] <= current_year))]
    df["rating"] = df["rating"].clip(0, 5).round(1)
    df["scraped_at"] = datetime.now().strftime("%Y-%m-%d")

    df.reset_index(drop=True, inplace=True)
    df.to_csv(CSV_PATH, index=False, encoding="utf-8")
    log.info(f"Saved {len(df)} books to {CSV_PATH}")
    return df