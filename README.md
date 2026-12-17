# Retail Intelligence Platform

A local Python and SQLite prototype inspired by merchandise incident reporting. It is an independent, educational project; it is not affiliated with Target or any retail company. All supplied sample records are fictional.

## Features

- Enter a fictional merchandise case with its ID, date, exact time, item, quantity, price and recovery status.
- Calculate total merchandise value and estimated unrecovered loss in integer cents.
- Store cases in SQLite so records persist after restarting the app.
- View case count, total value, loss value and case-level recovery rate.
- Select a date in the case chart to inspect individual timestamps; filter by recovery status.
- Populate an idempotent set of fictional demo cases.
- Reject invalid input and duplicate case IDs.

## Quick start

Python 3.10+ recommended. No external Python packages required.

```bash
python3 main.py
```

Open http://127.0.0.1:8000. Select **Load fictional demo cases**, click a date, then try saving a new fictional incident. Stop with Control-C. The SQLite database is created locally and excluded from Git.

Run tests:

```bash
python3 -m unittest discover -s tests -v
```

## How it works

`main.py` handles validation, money math, persistence, queries and summarizes cases. `local_web.py` serves local HTML and JSON endpoints using Python's built-in threaded HTTP server. `static/app.js` sends requests and renders the returned case metrics and history.

The original command-line script provided by the project owner is preserved in `original_cli.py`; its core merchandise value and loss calculation inspired the dashboard. The dashboard implementation was created with AI assistance.

## Limitations and next steps

Only full recovery or no recovery is supported. Add partial recovery, case editing, merchandise categories, CSV export and multi-store analytics as future work. This is a local development prototype without user authentication; do not deploy publicly or enter real incident data, receipt data, personal information, or confidential employer records.
