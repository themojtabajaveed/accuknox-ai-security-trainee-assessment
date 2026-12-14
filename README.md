# AI Security Engineer Trainee assessment

Three small Python tasks, standard library only, with tests.

## What is here

| Task | File | What it does |
| --- | --- | --- |
| 1 | `books_api.py` | Fetches books from a REST API, stores them in SQLite, prints them |
| 2 | `scores_chart.py` | Fetches test scores from an API, computes the average, writes a bar chart as SVG |
| 3 | `csv_to_sqlite.py` | Reads a users CSV and inserts the rows into SQLite |

Fixtures: `scores.json` for task 2, `users.csv` for task 3.

## Run

```bash
python3 books_api.py "python programming" --db books.db
python3 -m http.server 8000 &
python3 scores_chart.py --url http://127.0.0.1:8000/scores.json --out scores.svg
python3 csv_to_sqlite.py users.csv --db users.db
```

## Test

```bash
python3 -m unittest discover -v
```

11 tests, no network required: the API tests run against a local HTTP server serving a fixture.

## Assumptions

- The book source is the Open Library search API, which needs no key and returns title, author and first publication year. Any endpoint with the same shape works via `--url`.
- There is no canonical public API for student scores, so `scores_chart.py` accepts any URL returning `{"students": [{"name": ..., "score": ...}]}` or a bare list of the same objects. `scores.json` is the bundled fixture.
- The bar chart is written as SVG with no third party library, so the script runs anywhere Python does. Swap in matplotlib if a raster image is preferred.
- The CSV import rejects rows with a blank name or email and skips duplicate emails, so re-running it is safe.
- SQLite files are created where `--db` points.
