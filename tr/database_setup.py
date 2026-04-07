"""Database setup script for the Django bookstore project.

This script creates the MySQL database and user used by Django.

- Database: bookstore_db
- User: book
- Password: bookpassword
- Host: localhost
- Port: 3306

Run this file with the project virtual environment:
    c:/Users/HP/Downloads/tr/.venv/Scripts/python.exe database_setup.py
"""

import mysql.connector

DB_NAME = "bookstore_db"
DB_USER = "book"
DB_PASSWORD = "bookpassword"
DB_HOST = "localhost"
DB_PORT = 3306
ROOT_USER = "root"
ROOT_PASSWORD = "admin"


def main():
    print("Database setup script starting...")

    try:
        conn = mysql.connector.connect(
            host=DB_HOST,
            user=ROOT_USER,
            password=ROOT_PASSWORD,
            port=DB_PORT,
        )
        cursor = conn.cursor()

        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_NAME}")
        print(f"Database created or already exists: {DB_NAME}")

        cursor.execute(
            f"CREATE USER IF NOT EXISTS '{DB_USER}'@'{DB_HOST}' IDENTIFIED BY '{DB_PASSWORD}'"
        )
        print(f"Database user created or already exists: {DB_USER}@{DB_HOST}")

        cursor.execute(
            f"GRANT ALL PRIVILEGES ON {DB_NAME}.* TO '{DB_USER}'@'{DB_HOST}'"
        )
        print(f"Granted privileges to {DB_USER} on {DB_NAME}")

        cursor.execute("FLUSH PRIVILEGES")

        conn.commit()
        cursor.close()
        conn.close()

        print("\nDatabase setup completed successfully.")
        print(f"Database: {DB_NAME}")
        print(f"User: {DB_USER}")
        print(f"Password: {DB_PASSWORD}")
        print(f"Host: {DB_HOST}")
        print(f"Port: {DB_PORT}")

    except mysql.connector.Error as error:
        print(f"Error while setting up database: {error}")


if __name__ == "__main__":
    main()
