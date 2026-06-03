# PostgreSQL ltree Hierarchical Database Project

This project is an academic pet project designed for the **Advanced Database Systems** course. It compares traditional **Adjacency List** modeling (using Recursive CTEs) against PostgreSQL's advanced **`ltree`** extension (Materialized Path modeling with GiST indexing) on a 1,486-node e-commerce product category hierarchy.

---

## Project Structure

*   `requirements.txt`: Python package dependencies (`psycopg2-binary`, `networkx`, `matplotlib`, `python-dotenv`).
*   `.env`: Database connection settings (configured to `localhost:5432` with password `1234`).
*   `01_setup_database.py`: Automated Python script to initialize database, enable `ltree`, create tables, generate hierarchy, and bulk insert data.
*   `02_traditional_queries.sql`: SQL benchmarks for traditional Recursive CTE query plans.
*   `03_ltree_queries.sql`: SQL benchmarks for the `ltree` extension queries (descendants, ancestors, lquery matching, GiST index optimization).
*   `04_visualize_tree.py`: Python script to query the hierarchy, compute tree layout, and generate `category_tree.png`.
*   `category_tree.png`: Generated tree chart visualizing the categories hierarchy (subset of Electronics and Books branches).
*   `academic_report.md`: Completed formal project report ready for submission.
*   `presentation_guide.md`: Slide-by-slide guide and spoken script for a 10-15 minute presentation.

---

## Getting Started

### 1. Prerequisites
Ensure you have Python 3.x installed and local PostgreSQL 17 server running.

### 2. Install Dependencies
Open your terminal (PowerShell) and run:
```bash
pip install -r requirements.txt
```

### 3. Initialize Database and Generate Data
Run the database setup script. This will create a fresh database `pg_hierarchy_db` and insert 1,486 category nodes.
```bash
python 01_setup_database.py
```

### 4. Run Traditional CTE Benchmarks
Run the SQL script for Adjacency List modeling:
```powershell
$env:PGPASSWORD="1234"
& "C:\Program Files\PostgreSQL\17\bin\psql.exe" -h localhost -p 5432 -U postgres -d pg_hierarchy_db -f 02_traditional_queries.sql
```

### 5. Run pg_ltree Benchmarks
Run the SQL script for the ltree extension (including GiST index optimization):
```powershell
$env:PGPASSWORD="1234"
& "C:\Program Files\PostgreSQL\17\bin\psql.exe" -h localhost -p 5432 -U postgres -d pg_hierarchy_db -f 03_ltree_queries.sql
```

### 6. Generate Visualization
Run the visualization script to refresh the category tree chart:
```bash
python 04_visualize_tree.py
```
This outputs `category_tree.png` into the project directory, showing the visual hierarchy branches for Electronics and Books.
