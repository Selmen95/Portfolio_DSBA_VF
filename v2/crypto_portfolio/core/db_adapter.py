"""
Portfolio Adapter module for synchronizing business logic with the SQL database.
Provides a clean API for app.py to interact with User assets and settings.
"""
from typing import List, Optional
from ..extensions import db
from .models import User, Asset, Transaction, Goal, Alert, Simulation, Dividend, Post, AutoTradeSettings

class DBPortfolioAdapter:
    """
    Adapter class that bridges the gap between the application routes and the User model.
    It encapsulates database operations for a specific user's portfolio.
    """
    def __init__(self, user: User):
        """Initialize adapter for a specific authenticated user."""
        self.user = user

    # --- Assets ---
    @property
    def assets(self):
        """Returns all assets owned by the user."""
        return self.user.assets.all()

    def add_asset(self, asset: Asset):
        """Adds a new asset to the user's portfolio."""
        asset.user_id = self.user.id
        db.session.add(asset)

    def get_assets(self) -> List[Asset]:
        """Utility method to get assets as a list."""
        return self.assets

    def remove_asset(self, asset_id: str):
        """Deletes an asset from the database by ID."""
        asset = Asset.query.filter_by(id=asset_id, user_id=self.user.id).first()
        if asset:
            db.session.delete(asset)

    # --- Transactions ---
    def add_transaction(self, transaction: Transaction):
        """Records a new transaction."""
        transaction.user_id = self.user.id
        db.session.add(transaction)

    def get_transactions(self) -> List[Transaction]:
        """Retrieves all user transactions ordered by date descending."""
        return self.user.transactions.order_by(Transaction.date.desc()).all()

    # --- Goals ---
    def add_goal(self, goal: Goal):
        """Creates a new financial goal."""
        goal.user_id = self.user.id
        db.session.add(goal)

    def get_goals(self) -> List[Goal]:
        """Retrieves all user goals."""
        return self.user.goals.all()

    def remove_goal(self, goal_id: str):
        """Deletes a goal by ID."""
        goal = Goal.query.filter_by(id=goal_id, user_id=self.user.id).first()
        if goal:
            db.session.delete(goal)

    # --- Alerts ---
    def add_alert(self, alert: Alert):
        """Sets a new price alert."""
        alert.user_id = self.user.id
        db.session.add(alert)

    def get_alerts(self) -> List[Alert]:
        """Retrieves all active alerts."""
        return self.user.alerts.all()

    # --- Simulations ---
    def add_simulation(self, simulation: Simulation):
        """Saves a hypothetical investment simulation."""
        simulation.user_id = self.user.id
        db.session.add(simulation)

    def get_simulations(self) -> List[Simulation]:
        """Retrieves all saved simulations."""
        return self.user.simulations.all()

    def remove_simulation(self, sim_id: str):
        """Deletes a simulation by ID."""
        sim = Simulation.query.filter_by(id=sim_id, user_id=self.user.id).first()
        if sim:
            db.session.delete(sim)

    # --- Dividends ---
    def add_dividend(self, dividend: Dividend):
        """Records a dividend payment."""
        dividend.user_id = self.user.id
        db.session.add(dividend)

    def get_dividends(self) -> List[Dividend]:
        """Retrieves all dividends ordered by payment date."""
        return self.user.dividends.order_by(Dividend.payment_date).all()

    # --- Posts ---
    def add_post(self, post: Post):
        """Adds a post to the community forum."""
        # community posts might be global, but here we link to user if we want
        # for now, lets just save them
        if not post.user_id:
            post.user_id = self.user.id
        db.session.add(post)

    def get_posts(self) -> List[Post]:
        """Retrieves all community posts globally."""
        return Post.query.order_by(Post.date.desc()).all()

    # --- User Profile ---
    def get_user_profile(self):
        """Alias to access the current user instance."""
        return self.user

    def update_user_profile(self, data_obj):
        """Updates user profile fields from a data object or dictionary."""
        # data_obj is likely a User or UserProfile object or dict
        # We update self.user fields
        if hasattr(data_obj, 'to_dict'):
            data = data_obj.to_dict()
        else:
            data = data_obj.__dict__
        
        # Mapping
        if 'full_name' in data: self.user.full_name = data['full_name']
        if 'age' in data: self.user.age = data['age']
        if 'profession' in data: self.user.profession = data['profession']
        if 'total_net_worth' in data: self.user.total_net_worth = data['total_net_worth']
        if 'monthly_contribution' in data: self.user.monthly_contribution = data['monthly_contribution']
        if 'email_notifications' in data: self.user.email_notifications = data['email_notifications']
        if 'weekly_reports' in data: self.user.weekly_reports = data['weekly_reports']
        if 'default_currency' in data: self.user.default_currency = data['default_currency']
        if 'language' in data: self.user.language = data['language']
        if 'role' in data: self.user.role = data['role']

    # --- Settings ---
    def get_auto_trade_settings(self) -> AutoTradeSettings:
        """Retrieves or initializes auto-trading settings for the user."""
        if not self.user.auto_trade_settings:
            # Create default
            settings = AutoTradeSettings(user_id=self.user.id)
            db.session.add(settings)
            # Need flush to get ID if needed?
            return settings
        return self.user.auto_trade_settings

    def update_auto_trade_settings(self, settings):
        """Updates automation settings from an input object."""
        # Update existing
        current = self.get_auto_trade_settings()
        current.enabled = settings.enabled
        current.take_profit_percentage = settings.take_profit_percentage
        current.stop_loss_percentage = settings.stop_loss_percentage
        # ... copy other fields manually or via loop
        current.trading_pairs_str = ",".join(settings.trading_pairs) if isinstance(settings.trading_pairs, list) else settings.trading_pairs
