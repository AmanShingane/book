# Book Price Updater

A Django-based application that periodically fetches book data from the Google Books API and stores it in a MySQL database.

## Project Structure

```
.
├── bookstore/           # Django project settings
├── books/               # Django app for book management
├── price_updater.py     # Main script for fetching and updating book data
├── database_setup.py    # Database initialization script
├── manage.py            # Django management CLI
├── requirements.txt     # Python dependencies
└── README.md           # This file
```

## Requirements

- Python 3.10+
- MySQL 5.7+
- Virtual environment (recommended)

## Installation

### 1. Clone/Setup
```bash
cd c:\Users\HP\Downloads\tr
```

### 2. Create Virtual Environment
```bash
python -m venv .venv
.\.venv\Scripts\activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Setup Database
Run the database setup script to create the MySQL database and user:
```bash
python database_setup.py
```

**Default credentials:**
- Database: `bookstore_db`
- User: `book`
- Password: `bookpassword`
- Host: `localhost`

### 5. Apply Migrations
```bash
python manage.py migrate
```

## Usage

### Run the Book Price Updater
```bash
python price_updater.py
```

The script will:
1. Fetch books from Google Books API (multiple queries and pages)
2. Update or create book records in the MySQL database
3. Log progress to console and `price_updater.log`
4. Repeat every 10 minutes

### Access Django Admin (Optional)
```bash
python manage.py createsuperuser
python manage.py runserver
```

Then visit `http://localhost:8000/admin/`

## Configuration

Edit `price_updater.py` to customize:
- `SEARCH_QUERIES`: List of search terms
- `PAGE_SIZE`: Results per API call (max 40)
- `MAX_PAGES_PER_QUERY`: Pages to fetch per query
- `TOTAL_BOOKS_TARGET`: Target number of unique books

## Database Schema

### books_book Table
| Column | Type | Description |
|--------|------|-------------|
| id | BigAutoField | Primary key |
| title | CharField(200) | Book title |
| author | CharField(200) | Author name(s) |
| price | DecimalField(10,2) | Book price in rupees |
| stock | IntegerField | Stock quantity |

## Troubleshooting

**MySQL Connection Error:**
- Ensure MySQL is running on `localhost:3306`
- Check database user credentials in `bookstore/settings.py`

**Django Import Error:**
- Activate virtual environment: `.\.venv\Scripts\activate`
- Ensure all packages are installed: `pip install -r requirements.txt`

**API Rate Limiting:**
- Script includes delays between API calls
- If errors persist, increase delay times in `price_updater.py`

## Logs

- Console output: Real-time updates
- `price_updater.log`: Full execution history with timestamps

## License

Internal use only
