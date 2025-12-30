"""
Financial News API aggregator.
Fetches and parses RSS feeds from various sources like CoinTelegraph and Yahoo Finance.
"""
import requests
import xml.etree.ElementTree as ET
from datetime import datetime
import time
import logging

# Configure local logger for the module
logger = logging.getLogger(__name__)

class FinancialNewsAPI:
    """
    Static utility class to aggregate financial and crypto news.
    Uses XML parsing to extract headlines from RSS feeds.
    """
    @staticmethod
    def fetch_crypto_news():
        """
        Fetches cryptocurrency news from the CoinTelegraph RSS feed.
        :return: List of news item dictionaries.
        """
        try:
            url = "https://cointelegraph.com/rss"
            response = requests.get(url, timeout=5)
            response.raise_for_status()
            
            root = ET.fromstring(response.content)
            news_items = []
            
            for item in root.findall('.//item')[:10]:
                news_items.append({
                    'title': item.find('title').text,
                    'link': item.find('link').text,
                    'published': item.find('pubDate').text,
                    'source': 'CoinTelegraph',
                    'category': 'Crypto'
                })
            return news_items
        except Exception as e:
            logger.error(f"Error fetching crypto news: {e}")
            return []

    @staticmethod
    def fetch_finance_news():
        """
        Fetches global finance news from the Yahoo Finance RSS feed.
        :return: List of news item dictionaries.
        """
        try:
            url = "https://finance.yahoo.com/news/rssindex"
            response = requests.get(url, timeout=5)
            response.raise_for_status()
            
            root = ET.fromstring(response.content)
            news_items = []
            
            for item in root.findall('.//item')[:10]:
                news_items.append({
                    'title': item.find('title').text,
                    'link': item.find('link').text,
                    'published': item.find('pubDate').text,
                    'source': 'Yahoo Finance',
                    'category': 'Finance'
                })
            return news_items
        except Exception as e:
            logger.error(f"Error fetching finance news: {e}")
            return []

    @classmethod
    def get_all_news(cls):
        """
        Combines news from all enabled sources into a single stream.
        :return: Interleaved list of news items.
        """
        crypto = cls.fetch_crypto_news()
        finance = cls.fetch_finance_news()
        
        all_news = crypto + finance
        return all_news
