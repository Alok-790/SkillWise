from passlib.context import CryptContext
from jose import JWTError, jwt
from datetime import datetime, timedelta

# -------------------------------
# ✅ Configuration
# -------------------------------
SECRET_KEY = "supersecretkey"  # Replace with environment variable in production
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60

# -------------------------------
# ✅ Password Hashing Context
# -------------------------------
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# -------------------------------
# ✅ Hash password using bcrypt
# -------------------------------
def hash_password(password: str) -> str:
    return pwd_context.hash(password)

# -------------------------------
# ✅ Verify password with hash
# -------------------------------
def verify_password(plain: str, hashed: str) -> bool:
    return pwd_context.verify(plain, hashed)

# -------------------------------
# ✅ Create JWT token
# -------------------------------
def create_access_token(data: dict, expires_delta: timedelta = None) -> str:
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

# -------------------------------
# ✅ Decode JWT token to get user ID
# -------------------------------
def decode_access_token(token: str) -> str | None:
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload.get("sub")
    except JWTError:
        return None
