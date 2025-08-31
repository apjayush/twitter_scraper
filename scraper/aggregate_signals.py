"""
Aggregate features into trading signals and calculate confidence intervals.

Usage:
    python aggregate_signals.py
"""
import pandas as pd
import pickle
import numpy as np
from scipy.stats import bootstrap

PARQUET_PATH = "../output/cleaned_tweets.parquet"
FEATURES_PATH = "../output/tweet_features.pkl"
SIGNALS_PATH = "../output/trading_signals.csv"

"""
Step 1: Load cleaned tweets from Parquet
"""
df = pd.read_parquet(PARQUET_PATH)

"""
Step 2: Load TF-IDF features
"""
with open(FEATURES_PATH, "rb") as f:
    data = pickle.load(f)
X = data['features']

"""
Step 3: Prepare engagement metrics (fill missing with 0)
"""
for metric in ['likes', 'retweets', 'replies']:
    if metric in df.columns:
        df[metric] = df[metric].fillna(0)
    else:
        df[metric] = 0

"""
Step 4: Aggregate features into trading signal
"""
mean_tfidf = np.asarray(X.mean(axis=1)).ravel()
signal = 0.7 * mean_tfidf + 0.1 * df['likes'] + 0.1 * df['retweets'] + 0.1 * df['replies']
df['trading_signal'] = signal

"""
Step 5: Calculate confidence interval for trading signals
"""
def get_confidence_interval(arr):
    res = bootstrap((arr,), np.mean, confidence_level=0.95, n_resamples=1000, method='basic')
    return res.confidence_interval.low, res.confidence_interval.high

low, high = get_confidence_interval(signal)

"""
Step 6: Save signals and confidence interval
"""
df[['timestamp', 'username', 'content', 'trading_signal']].to_csv(SIGNALS_PATH, index=False)

with open('../output/signal_confidence.txt', 'w') as f:
    f.write(f"95% confidence interval for trading signals: [{low:.4f}, {high:.4f}]\n")

print(f"Trading signals saved to {SIGNALS_PATH}")
print(f"Confidence interval saved to ../output/signal_confidence.txt")
