# SAST_Discover_Cambodia_Travel_Lab
This is a testing project of SST at 14-Dec-2026

## Discover Cambodia Travel
Fictional tourism website for secure software development training. Contains intentional SQL injection and reflected XSS. No real customer data, bookings or payments. Run locally or in an access-restricted training environment only; do not expose the vulnerable application publicly.

## Run
`python -m venv .venv` then activate the environment, `pip install -r requirements.txt`, and `python app.py`. Open http://127.0.0.1:5000. SQLite initializes automatically with six sample tours. On Render use the included blueprint or Python web service with build command `pip install -r requirements.txt` and start command `gunicorn app:app`. Render's default filesystem is ephemeral. Use a private repository and restricted service access; otherwise run locally.

## SAST
Import the repository into Snyk Code or authenticate the CLI and run `snyk code test`. Actual findings depend on scanner version and configuration. Do not enter real personal data. See STUDENT-LAB.md for the assessment.
