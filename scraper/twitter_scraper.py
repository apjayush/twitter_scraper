"""
TwitterScraper: Scrapes tweets with target hashtags using Selenium.
Handles rate limiting and anti-bot measures.
"""
import time
import random
import os
from dotenv import load_dotenv
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.keys import Keys
from selenium.common.exceptions import NoSuchElementException, WebDriverException
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from loguru import logger

TARGET_HASHTAGS = ["#nifty50", "#sensex", "#intraday", "#banknifty"]
TWEET_LIMIT = 2000

class TwitterScraper:
    def login(self):
        self.driver.get("https://twitter.com/")
        time.sleep(random.uniform(2, 4))
        logger.info("Clicking Sign in button...")
        sign_in_btn = WebDriverWait(self.driver, 15).until(
            EC.element_to_be_clickable((By.XPATH, '//a[@data-testid="loginButton"]')))
        sign_in_btn.click()
        logger.info("Waiting for username field...")
        username_input = WebDriverWait(self.driver, 15).until(
            EC.presence_of_element_located((By.NAME, "text")))
        logger.info("Entering username...")
        username_input.send_keys(self.username)
        logger.info("Clicking Next button after username...")
        next_btn = WebDriverWait(self.driver, 15).until(
            EC.element_to_be_clickable((By.XPATH, '//button[@role="button" and .//span[text()="Next"]]')))
        next_btn.click()
        logger.info("Waiting for password field...")
        password_input = WebDriverWait(self.driver, 15).until(
        EC.presence_of_element_located((By.NAME, "password")))
        logger.info("Entering password...")
        password_input.send_keys(self.password)
        time.sleep(2)
        logger.info("Waiting for Log in button to be enabled...")
        login_btn = WebDriverWait(self.driver, 15).until(
            EC.presence_of_element_located((By.XPATH, '//button[@data-testid="LoginForm_Login_Button"]')))
        is_enabled = login_btn.is_enabled()
        logger.info(f"Log in button enabled state: {is_enabled}")
        if is_enabled:
            login_btn.click()
            logger.info("Clicked Log in button.")
        else:
            logger.warning("Log in button is disabled. Trying to send Enter key to password field.")
            password_input.send_keys(Keys.RETURN)
        time.sleep(random.uniform(2, 4))
    def __init__(self):
        chrome_options = Options()
        # chrome_options.add_argument("--headless")  # Disable headless for GUI mode
        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--lang=en")
        self.driver = webdriver.Chrome(options=chrome_options)
        self.tweets = []
        # Load credentials from .env file
        load_dotenv()
        self.username = os.getenv('TWITTER_USERNAME')
        self.password = os.getenv('TWITTER_PASSWORD')

    def search_hashtag(self, hashtag):
        logger.info(f"Searching for hashtag using search bar: {hashtag}")
        # Find and focus the search bar
        search_input = WebDriverWait(self.driver, 15).until(
            EC.presence_of_element_located((By.XPATH, '//input[@data-testid="SearchBox_Search_Input"]')))
        search_input.click()
        search_input.clear()
        search_input.send_keys(hashtag)
        search_input.send_keys(Keys.RETURN)
        logger.info("Hashtag entered and search submitted. Waiting for results...")
        # Wait for articles to appear
        WebDriverWait(self.driver, 15).until(
            EC.presence_of_element_located((By.XPATH, '//article[@role="article"]')))
        time.sleep(random.uniform(2, 4))

    def scrape_tweets(self):
        self.login()
        # Wait longer after login to ensure session is established
        logger.info("Waiting after login to ensure session is established...")
        time.sleep(5)
        # Check for successful login by looking for profile icon
        try:
            WebDriverWait(self.driver, 15).until(
                EC.presence_of_element_located((By.XPATH, '//a[contains(@href, "/settings/profile")]')))
            logger.info("Login verified by profile icon.")
        except Exception:
            logger.warning("Profile icon not found. Login may not be successful.")
        for hashtag in TARGET_HASHTAGS:
            self.search_hashtag(hashtag)
            # Log current URL after navigation
            current_url = self.driver.current_url
            logger.info(f"Current URL after navigation: {current_url}")
            # If redirected to home, retry navigation
            if "home" in current_url or current_url == "https://x.com/":
                logger.warning("Redirected to home page. Retrying hashtag navigation...")
                self.search_hashtag(hashtag)
                current_url = self.driver.current_url
                logger.info(f"Current URL after retry: {current_url}")
            last_height = self.driver.execute_script("return document.body.scrollHeight")
            while len(self.tweets) < TWEET_LIMIT:
                cards = self.driver.find_elements(By.XPATH, '//article[@role="article"]')
                for card in cards:
                    try:
                        tweet = self.parse_tweet(card)
                        if tweet and tweet not in self.tweets:
                            self.tweets.append(tweet)
                    except Exception as e:
                        logger.warning(f"Error parsing tweet: {e}")
                self.driver.find_element(By.TAG_NAME, 'body').send_keys(Keys.END)
                time.sleep(random.uniform(1, 2))
                new_height = self.driver.execute_script("return document.body.scrollHeight")
                if new_height == last_height:
                    break
                last_height = new_height
                if len(self.tweets) % 100 == 0:
                    logger.info(f"Collected {len(self.tweets)} tweets...")
        logger.info(f"Total tweets collected: {len(self.tweets)}")
        return self.tweets

    def parse_tweet(self, card):
        try:
            username = card.find_element(By.XPATH, './/div[@dir="ltr"]/span').text
            timestamp = card.find_element(By.XPATH, './/time').get_attribute('datetime')
            content = card.find_element(By.XPATH, './/div[@lang]').text
            engagement = self.get_engagement(card)
            mentions = [w for w in content.split() if w.startswith('@')]
            hashtags = [w for w in content.split() if w.startswith('#')]
            return {
                "username": username,
                "timestamp": timestamp,
                "content": content,
                "engagement": engagement,
                "mentions": mentions,
                "hashtags": hashtags
            }
        except NoSuchElementException:
            return None

    def get_engagement(self, card):
        try:
            stats = card.find_elements(By.XPATH, './/div[@data-testid="like"]//span')
            likes = stats[0].text if stats else '0'
            stats = card.find_elements(By.XPATH, './/div[@data-testid="retweet"]//span')
            retweets = stats[0].text if stats else '0'
            stats = card.find_elements(By.XPATH, './/div[@data-testid="reply"]//span')
            replies = stats[0].text if stats else '0'
            return {"likes": likes, "retweets": retweets, "replies": replies}
        except Exception:
            return {"likes": '0', "retweets": '0', "replies": '0'}

    def close(self):
        self.driver.quit()
