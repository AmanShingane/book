import mysql.connector

try:
    # Connect to MySQL
    conn = mysql.connector.connect(
        host='localhost',
        user='book',
        password='bookpassword',
        database='bookstore_db'
    )
    cursor = conn.cursor()

    # Check tables
    cursor.execute("SHOW TABLES")
    tables = cursor.fetchall()
    print("Tables in bookstore_db:")
    for table in tables:
        print(f"  - {table[0]}")

    # Check books table
    cursor.execute("SELECT COUNT(*) FROM books_book")
    count = cursor.fetchone()[0]
    print(f"\nTotal books in books_book table: {count}")

    if count > 0:
        cursor.execute("SELECT id, title, author, price, stock FROM books_book ORDER BY id DESC LIMIT 3")
        books = cursor.fetchall()
        print("\nLatest 3 books:")
        for book in books:
            print(f"  ID: {book[0]}")
            print(f"  Title: {book[1]}")
            print(f"  Author: {book[2]}")
            print(f"  Price: ${book[3]}")
            print(f"  Stock: {book[4]}")
            print()

    cursor.close()
    conn.close()

except Exception as e:
    print(f"Error: {e}")