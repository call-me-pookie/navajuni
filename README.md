# Nava Juni

A family morning paper. Each day's edition is a JSON file in `editions/`, written by a scheduled job and shown on a small web page.

- `editions/index.json`: `{ "latest": "YYYY-MM-DD", "dates": [newest first] }`
- `editions/YYYY-MM-DD.json`: one edition (see `SCHEMA.md`)
