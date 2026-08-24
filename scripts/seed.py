import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from datetime import date

from app.auth import get_password_hash
from app.database import SessionLocal
from app.models import Transaction, User

db = SessionLocal()

demo_user = db.query(User).filter_by(username="demo").first()
if not demo_user:
    demo_user = User(
        username="demo",
        email="demo@example.com",
        hashed_password=get_password_hash("demopass"),
    )
    db.add(demo_user)
    db.commit()
    db.refresh(demo_user)
else:
    db.query(Transaction).filter(Transaction.owner_id == demo_user.id).delete()
    db.commit()

sample_transactions = [
    Transaction(
        title="Grocery Run",
        amount=85.50,
        type="expense",
        category="Food",
        date=date(2024, 1, 15),
        owner_id=demo_user.id,
    ),
    Transaction(
        title="Monthly Salary",
        amount=3200.00,
        type="income",
        category="Job",
        date=date(2024, 1, 1),
        owner_id=demo_user.id,
    ),
    Transaction(
        title="Electric Bill",
        amount=120.00,
        type="expense",
        category="Utilities",
        date=date(2024, 1, 10),
        owner_id=demo_user.id,
    ),
    Transaction(
        title="Freelance Payment",
        amount=450.00,
        type="income",
        category="Freelance",
        date=date(2024, 1, 20),
        owner_id=demo_user.id,
    ),
    Transaction(
        title="Cinema Tickets",
        amount=24.00,
        type="expense",
        category="Entertainment",
        date=date(2024, 1, 22),
        owner_id=demo_user.id,
    ),
]

for txn in sample_transactions:
    db.add(txn)

db.commit()
db.close()

print("Sample data inserted.")
print("Username: demo")
print("Password: demopass")
