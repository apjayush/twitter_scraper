"""
Run the full market intelligence pipeline in one go.
"""
import subprocess
import sys

scripts = [
    "main.py",                # Scraping (if needed)
    "process_tweets.py",      # Cleaning/filtering
    "feature_engineering.py", # Feature engineering
    "visualize_tweets.py",    # Visualization
    "aggregate_signals.py"    # Signal aggregation
]

for script in scripts:
    print(f"\n--- Running {script} ---")
    result = subprocess.run([sys.executable, script], cwd="./scraper")
    if result.returncode != 0:
        print(f"Error running {script}. Stopping pipeline.")
        sys.exit(result.returncode)

print("\nPipeline completed successfully.")
