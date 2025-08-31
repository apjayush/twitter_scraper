# Real-Time Indian Stock Market Intelligence System

## Overview
This project collects, processes, and analyzes real-time Twitter/X data related to the Indian stock market. It extracts actionable trading signals from social media discussions using scalable, production-ready Python code.

## Features
- Scrapes tweets with hashtags: #nifty50, #sensex, #intraday, #banknifty
- Extracts username, timestamp, content, engagement, mentions, hashtags
- Cleans, deduplicates, and stores data in Parquet format
- Converts text to trading signals using ML techniques
- Visualizes large datasets efficiently
- Optimized for performance and scalability

## Setup Instructions
To get started, follow these steps:

1. **Clone the repository**
	```bash
	git clone <your-repo-url>
	cd <repo-folder>
	```
2. **Install Python 3.11**
	Ensure you are using Python 3.11 to avoid version mismatch errors.
3. **Create and activate a virtual environment**
	```bash
	python3.11 -m venv venv
	source venv/bin/activate
	```
4. **Install dependencies**
	```bash
	pip install -r requirements.txt
	```
5. **Run the entire pipeline**
	Execute all steps (scraping, processing, storage, analysis, and output) with one command:
	```bash
	python run_pipeline.py
	```


## Directory Structure
- `scraper/` — Twitter scraping logic
- `processing/` — Data cleaning and normalization
- `storage/` — Parquet storage
- `analysis/` — Signal generation and visualization
- `utils/` — Logging and helpers
- `docs/` — Technical documentation
- `output/` — Sample data and results

## Requirements
See `requirements.txt` for dependencies.

## License
MIT
