import os
import sys
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "bookstore.settings")
sys.path.append('.')
django.setup()

from books.models import Book

print("=" * 60)
print("MYSQL DATABASE VERIFICATION")
print("=" * 60)

# Check database connection
from django.db import connection
print(f"Database Engine: {connection.vendor}")
print(f"Database Name: {connection.settings_dict['NAME']}")
print(f"Database User: {connection.settings_dict['USER']}")

print("\n" + "=" * 60)
print("BOOKS IN DATABASE")
print("=" * 60)

books = Book.objects.all()
print(f"Total books: {books.count()}")

print("\nAll books:")
print("-" * 60)
for book in books:
    print(f"ID: {book.id}")
    print(f"Title: {book.title}")
    print(f"Author: {book.author}")
    print(f"Price: ${book.price}")
    print(f"Stock: {book.stock}")
    print("-" * 30)