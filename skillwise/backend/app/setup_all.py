# app/setup_all.py
from app.db import Base, engine, SessionLocal
from app.models.user import User
from app.models.quiz import Quiz, Question, Answer, QuizSubmission
from passlib.context import CryptContext

# Create tables
Base.metadata.create_all(bind=engine)

# Insert admin
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
db = SessionLocal()

hashed_password = pwd_context.hash("admin123")
admin = User(name="Admin", email="admin@example.com", password_hash=hashed_password, is_admin=True)
db.add(admin)
db.commit()
db.close()

print("✅ Tables created and admin user added.")
