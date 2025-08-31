"""
Main entry point for Twitter/X scraping.
Scrapes tweets with target hashtags and saves raw data for processing.
"""


import logging
import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from utils.logger import setup_logger

# TODO: Implement scraping logic

def main():
    setup_logger()
    logging.info("Starting Twitter/X scraper...")
    from twitter_scraper import TwitterScraper
    import pandas as pd
    import os
    scraper = TwitterScraper()
    tweets = scraper.scrape_tweets()
    scraper.close()
    # Save raw data for processing
    os.makedirs("../output", exist_ok=True)
    df = pd.DataFrame(tweets)
    df.to_json("../output/raw_tweets.json", orient="records", force_ascii=False)
    logging.info("Scraping complete.")

if __name__ == "__main__":
    main()
