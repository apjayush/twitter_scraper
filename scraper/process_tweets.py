"""
Process scraped tweets: filter for last 24 hours, clean, deduplicate, and save as Parquet.

Usage:
    python process_tweets.py
"""
import json
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
from datetime import datetime, timedelta
import unicodedata
import re

RAW_PATH = "../output/raw_tweets.json"
PARQUET_PATH = "../output/cleaned_tweets.parquet"

"""
Step 1: Load scraped tweets from JSON
"""
with open(RAW_PATH, "r", encoding="utf-8") as f:
    tweets = json.load(f)

"""
Step 2: Convert to DataFrame
"""
if isinstance(tweets, dict):
    tweets = list(tweets.values())
df = pd.DataFrame(tweets)

"""
Step 3: Filter for last 24 hours (UTC)
"""
def filter_last_24_hours(df):
    # Use UTC for both cutoff and tweet timestamps
    now = pd.Timestamp('2025-08-31', tz='UTC')
    cutoff = now - pd.Timedelta(days=1)
    def parse_time(ts):
        try:
            return pd.to_datetime(ts, utc=True)
        except Exception:
            return pd.NaT
    df['timestamp'] = df['timestamp'].apply(parse_time)
    return df[df['timestamp'] >= cutoff]

df = filter_last_24_hours(df)

"""
Step 4: Clean text fields (Unicode, whitespace)
"""
def clean_text(text):
    if not isinstance(text, str):
        return ""
    text = unicodedata.normalize("NFKC", text)
    text = re.sub(r"[\r\n]+", " ", text)
    text = text.strip()
    return text

for col in ['content', 'username']:
    if col in df.columns:
        df[col] = df[col].apply(clean_text)

"""
Step 5: Deduplicate tweets
"""
if 'id' in df.columns:
    df = df.drop_duplicates(subset=['id'])
else:
    df = df.drop_duplicates(subset=['content', 'timestamp'])

"""
Step 6: Save cleaned data to Parquet
"""
if not df.empty:
    table = pa.Table.from_pandas(df)
    pq.write_table(table, PARQUET_PATH)
    print(f"Saved {len(df)} cleaned tweets to {PARQUET_PATH}")
else:
    print("No tweets found from last 24 hours.")
