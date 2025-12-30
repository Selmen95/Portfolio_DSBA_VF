"""
CoinGecko API Wrapper for real-time market data fetching.
Provides methods for price retrieval, coin search, and historical chart data.
"""
import requests
from typing import Dict, Optional

class CoinGeckoAPI:
    """
    Interface for the CoinGecko public API.
    Handles rate-limited requests for cryptocurrency market data.
    """
    BASE_URL = "https://api.coingecko.com/api/v3"

    @staticmethod
    def get_price(coin_id: str, currency: str = "usd") -> Optional[float]:
        """
        Fetches the current price of a coin by its CoinGecko ID.
        :param coin_id: Unique identifier for the coin (e.g., 'bitcoin').
        :param currency: Target currency for the price (default 'usd').
        :return: Price as a float or None if request fails.
        """
        res = CoinGeckoAPI.get_prices([coin_id], currency)
        return res.get(coin_id)

    @staticmethod
    def get_prices(coin_ids: list[str], currency: str = "usd") -> Dict[str, float]:
        """
        Fetches current prices for multiple coins in a single batch.
        :param coin_ids: List of coin identifiers.
        :param currency: Target fiat currency.
        :return: Dictionary mapping coin_id to its current price.
        """
        try:
            if not coin_ids: return {}
            url = f"{CoinGeckoAPI.BASE_URL}/simple/price"
            params = {
                "ids": ",".join(coin_ids),
                "vs_currencies": currency
            }
            response = requests.get(url, params=params, timeout=5)
            response.raise_for_status()
            data = response.json()
            
            results = {}
            for cid in coin_ids:
                if cid in data and currency in data[cid]:
                    results[cid] = data[cid][currency]
            return results
        except requests.RequestException:
            return {}


    @staticmethod
    def search_coin(symbol: str) -> Optional[str]:
        """
        Searches for a coin by its trading symbol (ticker).
        :param symbol: Ticker symbol (e.g., 'BTC').
        :return: CoinGecko ID string if found, else None.
        """
        try:
            url = f"{CoinGeckoAPI.BASE_URL}/search"
            params = {"query": symbol}
            response = requests.get(url, params=params, timeout=5)
            response.raise_for_status()
            data = response.json()
            
            for coin in data.get("coins", []):
                if coin["symbol"].upper() == symbol.upper():
                    return coin["id"]
            return None
        except requests.RequestException:
            return None

    @staticmethod
    def get_coin_history(coin_id: str, days: int = 30, currency: str = "usd") -> Optional[list]:
        """
        Retrieves historical market data for charting.
        :param coin_id: Unique identifier for the coin.
        :param days: Number of historical days to retrieve.
        :param currency: Target fiat currency.
        :return: List of [timestamp, price] pairs.
        """
        try:
            url = f"{CoinGeckoAPI.BASE_URL}/coins/{coin_id}/market_chart"
            params = {
                "vs_currency": currency,
                "days": days,
                "interval": "daily"
            }
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            return data.get("prices", [])
        except requests.RequestException:
            return None
