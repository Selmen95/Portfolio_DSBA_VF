"""
Trading Engine module for executing orders on external exchanges via CCXT.
Handles authentication, connectivity verification, and automated trade execution.
"""
import ccxt
from typing import Optional, Dict, List
import logging
from .models import ExchangeCredential, User, Transaction, AutoTradeSettings
from ..utils.security import SecurityManager
from ..extensions import db
from datetime import datetime

# Local module logger
logger = logging.getLogger(__name__)

class TradingEngine:
    """
    Core engine that interacts with the CCXT library.
    It manages secure connections and provides high-level trading methods.
    """
    
    @staticmethod
    def get_exchange_client(credential: ExchangeCredential):
        """
        Creates an authenticated instance of a CCXT exchange client.
        :param credential: The exchange credentials stored in the DB (encrypted).
        :return: ccxt.Exchange object.
        """
        eid = credential.exchange_id.lower()
        if eid not in ccxt.exchanges:
            raise ValueError(f"Exchange {eid} not supported by CCXT")
            
        exchange_class = getattr(ccxt, eid)
        
        decrypted_key = SecurityManager.decrypt(credential.api_key_enc)
        decrypted_secret = SecurityManager.decrypt(credential.api_secret_enc)
        
        exchange = exchange_class({
            'apiKey': decrypted_key,
            'secret': decrypted_secret,
            'enableRateLimit': True,
        })
        return exchange

    @staticmethod
    def verify_connection(credential: ExchangeCredential) -> bool:
        """
        Tests if the provided credentials can successfully connect to the exchange.
        """
        try:
            client = TradingEngine.get_exchange_client(credential)
            client.fetch_balance()
            return True
        except Exception as e:
            logger.error(f"Connection verification failed for {credential.exchange_id}: {e}")
            return False
            
    @staticmethod
    def execute_auto_trade(user: User):
        """
        Logic for automated trade execution based on user strategy settings.
        Checks for active exchange connections and runs rule-based trading (Phase Implementation).
        """
        settings = user.auto_trade_settings
        if not settings or not settings.enabled:
            return
            
        creds = user.exchanges.filter_by(is_active=True).first()
        if not creds:
            logger.warning(f"No active exchange for user {user.username}")
            return
            
        try:
            client = TradingEngine.get_exchange_client(creds)
            # Strategy implementation placeholder for future development
            pass
        except Exception as e:
            logger.error(f"Auto trade execution error for user {user.username}: {e}")

    @staticmethod
    def place_order(user: User, symbol: str, side: str, amount: float, price: float = None):
        """
        Places a manual or automated order on the connected exchange.
        Records the successful transaction in the local database.
        """
        creds = user.exchanges.filter_by(is_active=True).first()
        if not creds:
            raise ValueError("No connected exchange found for the user.")
            
        client = TradingEngine.get_exchange_client(creds)
        order_type = 'limit' if price else 'market'
        
        try:
            if order_type == 'limit':
                order = client.create_order(symbol, order_type, side, amount, price)
            else:
                order = client.create_order(symbol, order_type, side, amount)
            
            # Persist transaction record
            txn = Transaction(
                user_id=user.id,
                symbol=symbol,
                type=side,
                quantity=amount,
                price=order.get('price', price),
                asset_name=symbol,
                asset_type='crypto',
                strategy='manual' if price else 'market_auto', 
                profit_loss=0
            )
            db.session.add(txn)
            db.session.commit()
            
            return order
        except Exception as e:
            logger.error(f"Order placement failed on {creds.exchange_id}: {e}")
            raise e
