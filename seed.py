"""
Database Seed Script

Creates initial users and sample financial records for testing.
"""
import sys
import os
from datetime import datetime, timedelta
import random

sys.path.insert(0, os.path.dirname(__file__))

from database import SessionLocal, create_tables
from models.user import User, UserRole
from models.financial_record import FinancialRecord, RecordType
from utils.security import hash_password


def seed_database():
    """Seed the database with initial users and sample financial records."""
    print("🌱 Starting database seeding...")
    
    create_tables()
    print("✅ Database tables created")
    
    db = SessionLocal()
    
    try:
        seed_users(db)
        seed_financial_records(db)
        
        print("\n🎉 Database seeding completed!")
        print("\n📋 Default credentials:")
        print("  Admin    → username: admin     | password: Admin123!")
        print("  Analyst  → username: analyst   | password: Analyst123!")
        print("  Viewer   → username: viewer    | password: Viewer123!")
        print("\n🚀 Start the server with: python main.py")
        print("📖 API docs available at:  http://localhost:8000/docs")
        
    except Exception as e:
        print(f"❌ Error during seeding: {e}")
        db.rollback()
        raise
    finally:
        db.close()


def seed_users(db):
    """Create default users with different roles."""
    print("\n👥 Creating default users...")
    
    users_data = [
        {
            "email": "admin@financedashboard.com",
            "username": "admin",
            "password": "Admin123!",
            "role": UserRole.ADMIN,
            "full_name": "System Administrator"
        },
        {
            "email": "analyst@financedashboard.com",
            "username": "analyst",
            "password": "Analyst123!",
            "role": UserRole.ANALYST,
            "full_name": "Finance Analyst"
        },
        {
            "email": "viewer@financedashboard.com",
            "username": "viewer",
            "password": "Viewer123!",
            "role": UserRole.VIEWER,
            "full_name": "Dashboard Viewer"
        }
    ]
    
    for user_data in users_data:
        existing_user = db.query(User).filter(User.username == user_data["username"]).first()
        
        if not existing_user:
            user = User(
                email=user_data["email"],
                username=user_data["username"],
                hashed_password=hash_password(user_data["password"]),
                role=user_data["role"],
                full_name=user_data["full_name"]
            )
            db.add(user)
            db.flush()
            print(f"  ✅ Created user: {user_data['username']} ({user_data['role'].value})")
        else:
            print(f"  ⏩ User already exists: {user_data['username']}")
    
    db.commit()


def seed_financial_records(db):
    """Create sample financial records for demonstration."""
    print("\n💰 Creating sample financial records...")
    
    admin_user = db.query(User).filter(User.username == "admin").first()
    if not admin_user:
        print("❌ Admin user not found, skipping record creation")
        return
    
    existing_count = db.query(FinancialRecord).filter(FinancialRecord.is_deleted == False).count()
    if existing_count > 0:
        print(f"  ⏩ Records already exist ({existing_count} records), skipping creation")
        return
    
    income_categories = ["salary", "freelance", "investment", "rental", "bonus", "dividends"]
    expense_categories = ["rent", "food", "transport", "utilities", "entertainment", "healthcare", "shopping"]
    
    base_date = datetime.now() - timedelta(days=90)
    records_added = 0
    
    for day in range(90):
        current_date = base_date + timedelta(days=day)
        num_records = random.randint(1, 3)
        
        for _ in range(num_records):
            record_type = random.choice([RecordType.INCOME, RecordType.EXPENSE])
            
            if record_type == RecordType.INCOME:
                category = random.choice(income_categories)
                amount = round(random.uniform(500, 5000), 2)
            else:
                category = random.choice(expense_categories)
                amount = round(random.uniform(50, 1000), 2)
            
            record = FinancialRecord(
                amount=amount,
                type=record_type,
                category=category,
                date=current_date.replace(hour=random.randint(9, 18), minute=random.randint(0, 59)),
                description=f"Sample {record_type.value} transaction",
                created_by=admin_user.id
            )
            
            db.add(record)
            records_added += 1
    
    db.commit()
    print(f"  ✅ Created {records_added} sample financial records")


if __name__ == "__main__":
    seed_database()
