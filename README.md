# Sentiment Analysis Dashboard (Flask)

Simple Flask app to upload a CSV of social media text, run sentiment analysis, and view charts and a sample table.

Quick start

1. Create and activate a virtual environment (Windows PowerShell):

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

2. Run the app:

```powershell
python app.py
```

3. Open http://127.0.0.1:5000 in your browser. Upload a CSV containing a `text` column.

Notes
- Uses VADER (`vaderSentiment`) for beginner-friendly sentiment labeling (Positive/Negative/Neutral).
- The processed file is saved to `uploads/processed.csv` inside the project folder.
