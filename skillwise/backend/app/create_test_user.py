from app.db import SessionLocal
from app.models.user import User
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
db = SessionLocal()

hashed_password = pwd_context.hash("test123")  # replace test123 with your actual password
user = User(name="Test User", email="test@example.com", password_hash=hashed_password)

db.add(user)
db.commit()
db.close()
