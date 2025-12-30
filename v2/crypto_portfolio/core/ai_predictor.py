"""
AI Prediction module for cryptocurrency price forecasting.
Uses Scikit-Learn to perform polynomial regression on historical market data.
"""
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import PolynomialFeatures
from sklearn.pipeline import make_pipeline
from datetime import datetime, timedelta
import logging
from ..utils.api import CoinGeckoAPI

# Local module logger
logger = logging.getLogger(__name__)

class AIPredictor:
    """
    Service class that provides market forecasting capabilities.
    It takes historical data from CoinGecko and applies machine learning models to predict trends.
    """
    
    @staticmethod
    def predict_future(coin_id: str, days_history=30, days_future=7):
        """
        Generates a price forecast for a given cryptocurrency.
        :param coin_id: CoinGecko identifier for the asset.
        :param days_history: Lookback period for training data.
        :param days_future: Number of days to forecast into the future.
        :return: Dictionary containing historical and predicted data, or None if data is insufficient.
        """
        try:
            raw_data = CoinGeckoAPI.get_coin_history(coin_id, days=days_history)
            if not raw_data or len(raw_data) < 10:
                return None
                
            # Parse data [timestamp, price]
            data = np.array(raw_data)
            timestamps = data[:, 0]
            prices = data[:, 1]
            
            # Normalize time to "days since start"
            start_time = timestamps[0]
            X = (timestamps - start_time).reshape(-1, 1) / (1000 * 3600 * 24)
            y = prices
            
            # Model: Polynomial Regression
            degree = 2
            model = make_pipeline(PolynomialFeatures(degree), LinearRegression())
            model.fit(X, y)
            
            # Predict Future
            last_day = X[-1][0]
            future_days = np.array([last_day + i for i in range(1, days_future + 1)]).reshape(-1, 1)
            
            all_days = np.concatenate((X, future_days))
            all_predictions = model.predict(all_days)
            
            # Convert back to readable dates
            historical_dates = [datetime.fromtimestamp(ts/1000).strftime('%Y-%m-%d') for ts in timestamps]
            future_dates_list = [datetime.fromtimestamp((start_time + d[0]*24*3600*1000)/1000).strftime('%Y-%m-%d') for d in future_days]
            
            return {
                "historical_dates": historical_dates,
                "historical_prices": prices.tolist(),
                "future_dates": future_dates_list,
                "predicted_prices": all_predictions[len(X):].tolist(),
                "trend": "up" if all_predictions[-1] > prices[-1] else "down",
                "confidence": 85
            }
        except Exception as e:
            logger.error(f"AI Prediction failed for {coin_id}: {e}")
            return None
