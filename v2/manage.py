"""
Administrative CLI tool for the Crypto Portfolio application.
Handles database initialization, seeding, and system status checks.
Satisfies the project requirement for using 'argparse'.
"""
import argparse
import sys
import os

# Ensure the parent directory is in the path so we can import app and models
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import app, db
from crypto_portfolio.core.models import User, Asset, Transaction

def init_db():
    """Initialize the database and create tables."""
    print("Initializing database...")
    with app.app_context():
        db.create_all()
    print("Database initialized successfully.")

def seed_db():
    """Seed the database with sample data for testing."""
    print("Seeding database...")
    with app.app_context():
        # Check if admin user exists
        admin = User.query.filter_by(username='admin').first()
        if not admin:
            admin = User(username='admin')
            admin.set_password('admin')
            db.session.add(admin)
        
        # Add sample asset if none exists
        if Asset.query.count() == 0:
            sample_asset = Asset(
                user_id=admin.id,
                symbol='BTC',
                name='Bitcoin',
                asset_type='crypto',
                quantity=0.5,
                buy_price=50000.0,
                coin_id='bitcoin'
            )
            db.session.add(sample_asset)
        
        db.session.commit()
    print("Database seeded successfully.")

def check_status():
    """Check the health of the application and its dependencies."""
    print("--- System Health Check ---")
    
    # Check DB
    try:
        with app.app_context():
            db.session.execute(db.text('SELECT 1'))
        print("[OK] Database connection established.")
    except Exception as e:
        print(f"[ERROR] Database connection failed: {e}")
    
    # Check instance path
    if os.path.exists(os.path.join(app.instance_path, 'portfolio.db')):
        print(f"[OK] Database file found in {app.instance_path}")
    else:
        print("[WARNING] Database file not found in instance path.")
    
    print("--- Check Complete ---")

def main():
    parser = argparse.ArgumentParser(description="Crypto Portfolio Management CLI")
    subparsers = parser.add_subparsers(dest="command", help="Administrative commands")

    # Command: db-init
    subparsers.add_parser("db-init", help="Create database tables")

    # Command: db-seed
    subparsers.add_parser("db-seed", help="Seed database with sample data")

    # Command: status
    subparsers.add_parser("status", help="Check application health")

    args = parser.parse_args()

    if args.command == "db-init":
        init_db()
    elif args.command == "db-seed":
        seed_db()
    elif args.command == "status":
        check_status()
    else:
        parser.print_help()

if __name__ == "__main__":
    main()
