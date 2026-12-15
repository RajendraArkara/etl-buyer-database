# ETL Buyer Database

An ETL pipeline that turns a messy Excel list of export buyers into a clean, normalized PostgreSQL database.

Built for **CV Arkara Surya Abadi**, a rattan and woven handicraft export business. Buyer leads were collected in spreadsheets with inconsistent formats: country names in two languages, stray spaces, missing `https://` in websites, empty rows and footnotes mixed into the data. This project designs a proper relational schema and loads the data into it automatically.

## Tech Stack

- **Python 3.10**: pandas, openpyxl, psycopg2, python-dotenv
- **PostgreSQL 18**
- **dbdiagram.io** for the ERD

## Database Design

The original spreadsheet was normalized into four tables:

| Table | Description |
|---|---|
| `country` | List of buyer countries |
| `buyer` | Buyer companies (name, website, country, lead status, source, buyer type) |
| `contact` | Contact persons and channels for each buyer |
| `detail_product` | Product requests from each buyer (specifications, MOQ) |

Relationships:
- One **country** has many **buyers**
- One **buyer** has many **contacts**
- One **buyer** has many **product requests**

<img width="1361" height="853" alt="ERD" src="https://github.com/user-attachments/assets/29106195-3b95-4edc-82e7-da2518872f49" />

Constraints used to protect data quality:
- `UNIQUE` on `country_name`, `company_name` and `email` to prevent duplicates
- `NOT NULL` on all foreign keys, so every contact and product request belongs to a buyer
- `CHECK (email IS NOT NULL OR telephone IS NOT NULL)` so every contact has at least one way to reach them
- `CHECK (moq > 0)`

The full schema is in [`sql/buyer_database.sql`](sql/buyer_database.sql).

## ETL Flow

```
Excel (.xlsx)  →  extract.py  →  transform.py  →  load.py  →  PostgreSQL
```

**Extract** (`extract.py`)
Reads the Excel file into a pandas DataFrame.

**Transform** (`transform.py`)
- Renames columns to match the database schema
- Drops columns that are not needed in the database
- Trims whitespace in all text columns
- Lowercases email addresses
- Normalizes country names (e.g. `Jerman` → `Germany`, `Belgia` → `Belgium`)
- Adds `https://` to websites that are missing it
- Removes empty rows and footnote rows (rows without a country)
- Removes duplicate buyers by company name

**Load** (`load.py`)
- Inserts new countries if they don't exist yet, then looks up their `country_id`
- Inserts buyers with `ON CONFLICT DO NOTHING`, so existing buyers are skipped
- Inserts contacts and product requests linked to the new `buyer_id`
- Uses parameterized queries (`%s`) to prevent SQL injection

The pipeline is **idempotent**: running it multiple times does not create duplicate data.

## Result

- 21 new buyers loaded on top of 40 existing ones (61 total)
- 3 new countries added automatically (Belgium, Denmark, France)

## How to Run

1. Clone the repository and create a virtual environment:
   ```
   python -m venv venv
   venv\Scripts\activate
   pip install -r requirements.txt
   ```
2. Create the database and run the schema in `sql/buyer_database.sql`
3. Create a `.env` file:
   ```
   DB_HOST=localhost
   DB_PORT=5432
   DB_NAME=buyer_database
   DB_USER=postgres
   DB_PASSWORD=your_password
   ```
4. Put the Excel file in the `data/` folder
5. Run the pipeline:
   ```
   python main.py
   ```

> The `data/` folder is not included in this repository because it contains real business contacts.

## Project Structure

```
etl-buyer-database/
├── data/                   # source Excel files (not committed)
├── sql/buyer_database.sql  # database schema
├── extract.py
├── transform.py
├── load.py
├── main.py                 # runs extract → transform → load
├── test_db.py              # database connection test
└── requirements.txt
```
