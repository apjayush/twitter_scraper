"""
Feature engineering: Convert tweet text to numerical features using TF-IDF.

Usage:
    python feature_engineering.py
"""
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
import numpy as np
import pickle

PARQUET_PATH = "../output/cleaned_tweets.parquet"
FEATURES_PATH = "../output/tweet_features.pkl"

"""
Step 1: Load cleaned tweets from Parquet
"""
df = pd.read_parquet(PARQUET_PATH)

"""
Step 2: Extract text content for feature engineering
"""
texts = df['content'].fillna("").tolist()

"""
Step 3: TF-IDF vectorization
"""
vectorizer = TfidfVectorizer(max_features=1000, stop_words='english')
X = vectorizer.fit_transform(texts)

"""
Step 4: Save features and vectorizer for downstream use
"""
with open(FEATURES_PATH, "wb") as f:
    pickle.dump({
        "features": X,
        "vectorizer": vectorizer,
        "tweet_indices": df.index.tolist()
    }, f)

print(f"TF-IDF features extracted and saved to {FEATURES_PATH}")
