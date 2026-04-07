"""
RedBeryl Intern Assessment - Python Task
=========================================
Script: price_updater.py

Task: Periodically fetch book data from Google Books API
      and update the Django database.
      Uses: requests, schedule, Django ORM

API Used:
    https://www.googleapis.com/books/v1/volumes?q=python&startIndex=0&maxResults=40

How to Run:
    python price_updater.py

Requirements:
    pip install requests schedule django
"""

import os
import sys
import django
import requests
import schedule
import time
import logging
from datetime import datetime
import random

# ─────────────────────────────────────────────
# Django Setup
# ─────────────────────────────────────────────
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "bookstore.settings")
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
django.setup()

from books.models import Book  # change 'books' to your actual Django app name

# ─────────────────────────────────────────────
# Logging
# ─────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler("price_updater.log")
    ]
)
logger = logging.getLogger(__name__)


# ─────────────────────────────────────────────
# Google Books API Configuration
# ─────────────────────────────────────────────
BASE_API_URL = "https://www.googleapis.com/books/v1/volumes"
SEARCH_QUERIES = ["python", "python programming", "python tutorial", "python book"]
MAX_RESULTS_PER_QUERY = 40
TOTAL_BOOKS_TARGET = 100  # Target to fetch more books


# ─────────────────────────────────────────────
# Step 1: Fetch data from Google Books API
# ─────────────────────────────────────────────
def fetch_books_from_api():
    """
    Fetches book data from Google Books API using multiple queries and pagination.
    Returns a cleaned list of book dicts.
    """
    all_books = []

    for query in SEARCH_QUERIES:
        logger.info(f"Fetching books for query: '{query}'")

        # Add delay between different queries
        if SEARCH_QUERIES.index(query) > 0:
            logger.info(f"Waiting 2 seconds before next query...")
            time.sleep(2)

        # Fetch multiple pages for each query
        for start_index in range(0, MAX_RESULTS_PER_QUERY, 40):  # Google Books API returns max 40 per request
            try:
                api_url = f"{BASE_API_URL}?q={query}&startIndex={start_index}&maxResults=40"
                logger.info(f"Fetching page with startIndex: {start_index}")

                response = requests.get(api_url, timeout=10)
                response.raise_for_status()

                raw_data = response.json()
                items = raw_data.get("items", [])

                if not items:
                    logger.info(f"No more items for query '{query}' at startIndex {start_index}")
                    break

                logger.info(f"Fetched {len(items)} books for query '{query}' (page {start_index//40 + 1})")

                for item in items:
                    info = item.get("volumeInfo", {})
                    sale_info = item.get("saleInfo", {})

                    title = info.get("title", "Unknown Title")
                    authors = ", ".join(info.get("authors", ["Unknown Author"]))
                    stock = random.randint(5, 100)

                    # Try to get real price from API, else assign a simulated price
                    retail_price = sale_info.get("retailPrice", {})
                    price = retail_price.get("amount", None)

                    if price is None:
                        price = round(random.uniform(199.0, 999.0), 2)

                    book_data = {
                        "title": title,
                        "author": authors,
                        "price": price,
                        "stock": stock
                    }

                    all_books.append(book_data)

                # Stop if we have enough books
                if len(all_books) >= TOTAL_BOOKS_TARGET:
                    break

                # Add delay between requests to avoid rate limiting
                time.sleep(1)

            except requests.exceptions.ConnectionError:
                logger.error(f"No internet connection for query '{query}'")
                continue
            except requests.exceptions.Timeout:
                logger.error(f"Request timed out for query '{query}'")
                continue
            except requests.exceptions.HTTPError as e:
                logger.error(f"HTTP error for query '{query}': {e}")
                # Add longer delay if we get rate limited
                if response.status_code == 503:
                    logger.info("Service unavailable, waiting longer before retry...")
                    time.sleep(5)
                continue
            except Exception as e:
                logger.error(f"Unexpected error for query '{query}': {e}")
                continue

        # Stop if we have enough books
        if len(all_books) >= TOTAL_BOOKS_TARGET:
            break

    # Remove duplicates based on title
    unique_books = []
    seen_titles = set()
    for book in all_books:
        if book["title"].lower() not in seen_titles:
            unique_books.append(book)
            seen_titles.add(book["title"].lower())

    logger.info(f"Total unique books fetched: {len(unique_books)}")
    return unique_books


# ─────────────────────────────────────────────
# Step 2: Update or Create Books in Django DB
# ─────────────────────────────────────────────
def update_books_in_db(books):
    """
    For each book from API:
    - If it exists in DB (by title) → update price and stock
    - If it doesn't exist → create a new entry
    Uses Django's update_or_create()
    """
    if not books:
        logger.warning("No book data to update.")
        return

    updated = 0
    created = 0

    for book in books:
        try:
            obj, was_created = Book.objects.update_or_create(
                title=book["title"],         # lookup field
                defaults={
                    "author": book["author"],
                    "price": book["price"],
                    "stock": book["stock"],
                }
            )

            if was_created:
                logger.info(f"[CREATED] '{obj.title}' by {obj.author} | Price: Rs {obj.price}")
                created += 1
            else:
                logger.info(f"[UPDATED] '{obj.title}' | New Price: Rs {obj.price}")
                updated += 1

        except Exception as e:
            logger.error(f"DB error for '{book['title']}': {e}")

    logger.info(f"\nSummary -> Created: {created} | Updated: {updated} | Total: {created + updated}")


# ─────────────────────────────────────────────
# Step 3: Main Job
# ─────────────────────────────────────────────
def run_job():
    """
    Main job that runs on schedule:
    Fetch from Google Books API → Update Django DB
    """
    logger.info("=" * 55)
    logger.info(f"Job started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    logger.info("=" * 55)

    books = fetch_books_from_api()
    update_books_in_db(books)

    logger.info("Job finished.\n")


# ─────────────────────────────────────────────
# Step 4: Schedule
# ─────────────────────────────────────────────
if __name__ == "__main__":
    logger.info("Price Updater Script Started.")
    logger.info("Schedule: Every 10 minutes\n")

    # Run immediately on start
    run_job()

    # Then repeat every 10 minutes
    schedule.every(10).minutes.do(run_job)

    while True:
        schedule.run_pending()
        time.sleep(1)