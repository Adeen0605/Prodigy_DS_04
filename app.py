import os
from flask import Flask, render_template, request, redirect, url_for, flash
import pandas as pd
try:
    from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
    _HAVE_VADER = True
except Exception:
    SentimentIntensityAnalyzer = None
    _HAVE_VADER = False

BASE_DIR = os.path.dirname(__file__)
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.secret_key = 'change-me-in-production'

if _HAVE_VADER:
    analyzer = SentimentIntensityAnalyzer()

    def _get_compound(text):
        return analyzer.polarity_scores(str(text))['compound']
else:
    print('Warning: vaderSentiment not installed — using simple fallback analyzer')
    # very small rule-based fallback (beginner-friendly)
    _POS = set(["good", "great", "happy", "love", "excellent", "best", "nice", "awesome", "like"])
    _NEG = set(["bad", "sad", "terrible", "hate", "worst", "angry", "awful", "dislike", "problem"])

    def _get_compound(text):
        s = str(text).lower()
        pos = sum(s.count(w) for w in _POS)
        neg = sum(s.count(w) for w in _NEG)
        if pos + neg == 0:
            return 0.0
        return (pos - neg) / (pos + neg)


def analyze_sentiment(text):
    if pd.isna(text):
        return 'Neutral'
    score = _get_compound(text)
    if score >= 0.05:
        return 'Positive'
    if score <= -0.05:
        return 'Negative'
    return 'Neutral'


def find_text_column(df):
    for c in df.columns:
        if c.lower() == 'text':
            return c
    for c in df.columns:
        if 'text' in c.lower() or 'content' in c.lower():
            return c
    return None


@app.route('/')
def home():
    return render_template('index.html')


@app.route('/upload', methods=['GET', 'POST'])
def upload():
    if request.method == 'POST':
        if 'file' not in request.files:
            flash('No file part')
            return redirect(request.url)
        file = request.files['file']
        if file.filename == '':
            flash('No selected file')
            return redirect(request.url)

        try:
            df = pd.read_csv(file)
        except Exception:
            flash('Failed to read CSV. Upload a valid CSV file.')
            return redirect(request.url)

        text_col = find_text_column(df)
        if text_col is None:
            flash("CSV must contain a column named 'text' or similar (e.g., 'content').")
            return redirect(request.url)

        df['sentiment'] = df[text_col].apply(analyze_sentiment)
        save_path = os.path.join(app.config['UPLOAD_FOLDER'], 'processed.csv')
        df.to_csv(save_path, index=False)
        flash('File processed successfully.')
        return redirect(url_for('dashboard'))

    return render_template('upload.html')


@app.route('/dashboard')
def dashboard():
    data_path = os.path.join(app.config['UPLOAD_FOLDER'], 'processed.csv')
    if not os.path.exists(data_path):
        flash('No processed data found. Please upload a CSV first.')
        return redirect(url_for('upload'))

    df = pd.read_csv(data_path)
    text_col = find_text_column(df)
    if text_col is None or 'sentiment' not in df.columns:
        flash('Processed file missing expected columns. Re-upload.')
        return redirect(url_for('upload'))

    counts = df['sentiment'].value_counts().to_dict()
    labels = ['Positive', 'Negative', 'Neutral']
    values = [int(counts.get(l, 0)) for l in labels]

    sample = df[[text_col, 'sentiment']].head(200).to_dict(orient='records')

    return render_template('dashboard.html', labels=labels, values=values, sample=sample, text_col=text_col)


if __name__ == '__main__':
    app.run(debug=True)
