from app.db import SessionLocal
from app.models.user import User
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
db = SessionLocal()

hashed_password = pwd_context.hash("admin123")
admin_user = User(
    name="Admin",
    email="admin@example.com",
    password_hash=hashed_password,
    is_admin=True
)

db.add(admin_user)
db.commit()
db.close()
