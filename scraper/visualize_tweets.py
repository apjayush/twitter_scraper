"""
Memory-efficient visualization of tweet data and features.

Usage:
    python visualize_tweets.py
"""
import pandas as pd
import matplotlib.pyplot as plt
import pickle
import numpy as np

PARQUET_PATH = "../output/cleaned_tweets.parquet"
FEATURES_PATH = "../output/tweet_features.pkl"

"""
Step 1: Load cleaned tweets from Parquet
"""
df = pd.read_parquet(PARQUET_PATH)

"""
Step 2: Sample data for memory efficiency
"""
sample_df = df.sample(n=min(500, len(df)), random_state=42) if len(df) > 500 else df

"""
Step 3: Plot tweet volume over time
"""
plt.figure(figsize=(8,4))
sample_df['timestamp'].dt.floor('H').value_counts().sort_index().plot()
plt.title('Tweet Volume Over Time (Sampled)')
plt.xlabel('Time (Hour)')
plt.ylabel('Tweet Count')
plt.tight_layout()
plt.savefig('../output/tweet_volume.png')
plt.close()

"""
Step 4: Plot engagement metrics distribution (if available)
"""
for metric in ['likes', 'retweets', 'replies']:
    if metric in sample_df.columns:
        plt.figure(figsize=(6,3))
        sample_df[metric].dropna().plot.hist(bins=30)
        plt.title(f'{metric.capitalize()} Distribution (Sampled)')
        plt.xlabel(metric.capitalize())
        plt.ylabel('Frequency')
        plt.tight_layout()
        plt.savefig(f'../output/{metric}_distribution.png')
        plt.close()

"""
Step 5: Plot top TF-IDF terms
"""
with open(FEATURES_PATH, "rb") as f:
    data = pickle.load(f)
vectorizer = data['vectorizer']
X = data['features']

# Get top terms by mean TF-IDF score
mean_tfidf = np.asarray(X.mean(axis=0)).ravel()
top_indices = mean_tfidf.argsort()[::-1][:20]
top_terms = np.array(vectorizer.get_feature_names_out())[top_indices]
top_scores = mean_tfidf[top_indices]

plt.figure(figsize=(10,5))
plt.bar(top_terms, top_scores)
plt.title('Top 20 TF-IDF Terms')
plt.xticks(rotation=45, ha='right')
plt.ylabel('Mean TF-IDF Score')
plt.tight_layout()
plt.savefig('../output/top_tfidf_terms.png')
plt.close()

print("Visualizations saved in ../output/")
