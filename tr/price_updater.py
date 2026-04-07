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
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "bookstore.settings")
sys.path.insert(0, BASE_DIR)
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
# Create Tables if Missing
# ─────────────────────────────────────────────
def create_tables_if_missing():
    """
    Creates the books_book table if it doesn't exist.
    Uses Django ORM to ensure compatibility.
    """
    from django.db import connection
    
    table_name = "books_book"
    
    # Check if table exists
    with connection.cursor() as cursor:
        cursor.execute("""
            SELECT COUNT(*) FROM information_schema.TABLES 
            WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = %s
        """, [table_name])
        
        table_exists = cursor.fetchone()[0] > 0
    
    if not table_exists:
        logger.info(f"Table '{table_name}' not found. Creating...")
        from django.core.management import call_command
        call_command('migrate', interactive=False, verbosity=0)
        logger.info(f"Table '{table_name}' created successfully.")
    else:
        logger.info(f"Table '{table_name}' already exists.")


# ─────────────────────────────────────────────
# Google Books API Configuration
# ─────────────────────────────────────────────
BASE_API_URL = "https://www.googleapis.com/books/v1/volumes"
SEARCH_QUERIES = ["python", "python programming", "python tutorial", "python book"]
PAGE_SIZE = 40
MAX_PAGES_PER_QUERY = 4
TOTAL_BOOKS_TARGET = 200  # Target unique books to fetch


# ─────────────────────────────────────────────
# Step 1: Fetch data from Google Books API
# ─────────────────────────────────────────────
def fetch_books_from_api():
    """
    Fetches book data from Google Books API using multiple queries and pagination.
    Returns a cleaned list of book dicts.
    """
    all_books = []

    for query_index, query in enumerate(SEARCH_QUERIES):
        logger.info(f"Fetching books for query: '{query}'")

        if query_index > 0:
            logger.info("Waiting 2 seconds before next query...")
            time.sleep(2)

        for page in range(MAX_PAGES_PER_QUERY):
            start_index = page * PAGE_SIZE
            try:
                params = {
                    "q": query,
                    "startIndex": start_index,
                    "maxResults": PAGE_SIZE,
                }
                logger.info(f"Fetching page {page + 1} for query '{query}'")

                response = requests.get(BASE_API_URL, params=params, timeout=15)
                response.raise_for_status()

                raw_data = response.json()
                items = raw_data.get("items", [])
                total_items = raw_data.get("totalItems", 0)

                if total_items == 0 or not items:
                    logger.info(f"No items returned for query '{query}' at page {page + 1}")
                    break

                logger.info(f"Fetched {len(items)} books for query '{query}' (page {page + 1})")

                for item in items:
                    info = item.get("volumeInfo", {})
                    sale_info = item.get("saleInfo", {})

                    title = info.get("title", "Unknown Title").strip()
                    authors = ", ".join(info.get("authors", ["Unknown Author"]))
                    stock = random.randint(5, 100)

                    retail_price = sale_info.get("retailPrice", {})
                    price = retail_price.get("amount")
                    if price is None:
                        price = round(random.uniform(199.0, 999.0), 2)

                    book_data = {
                        "title": title,
                        "author": authors,
                        "price": price,
                        "stock": stock,
                    }
                    all_books.append(book_data)

                if len(all_books) >= TOTAL_BOOKS_TARGET:
                    break

                time.sleep(1)

            except requests.exceptions.ConnectionError:
                logger.error(f"No internet connection for query '{query}'")
                break
            except requests.exceptions.Timeout:
                logger.error(f"Request timed out for query '{query}'")
                continue
            except requests.exceptions.HTTPError as e:
                status_code = getattr(e.response, 'status_code', None)
                logger.error(f"HTTP error for query '{query}' page {page + 1}: {e}")
                if status_code == 503:
                    logger.info("Service unavailable. Waiting 5 seconds before retry...")
                    time.sleep(5)
                continue
            except Exception as e:
                logger.error(f"Unexpected error for query '{query}' page {page + 1}: {e}")
                continue

        if len(all_books) >= TOTAL_BOOKS_TARGET:
            break

    unique_books = {}
    for book in all_books:
        key = (book["title"].lower(), book["author"].lower())
        unique_books[key] = book

    final_books = list(unique_books.values())
    logger.info(f"Total unique books fetched: {len(final_books)}")
    return final_books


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
                title=book["title"],
                author=book["author"],
                defaults={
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
    # Ensure tables exist
    create_tables_if_missing()
    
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