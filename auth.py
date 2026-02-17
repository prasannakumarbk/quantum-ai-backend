from jose import JWTError, jwt
from datetime import datetime, timedelta
from passlib.context import CryptContext

# ----------------------------------
# Security Config
# ----------------------------------
SECRET_KEY = "your_secret_key_here"   # Change in production
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60

# ----------------------------------
# Password Hashing (Fixed Version)
# Using pbkdf2_sha256 instead of bcrypt
# ----------------------------------
pwd_context = CryptContext(
    schemes=["pbkdf2_sha256"],
    deprecated="auto"
)


# ----------------------------------
# Hash Password
# ----------------------------------
def hash_password(password: str):
    return pwd_context.hash(password)


# ----------------------------------
# Verify Password
# ----------------------------------
def verify_password(plain_password: str, hashed_password: str):
    return pwd_context.verify(plain_password, hashed_password)


# ----------------------------------
# Create JWT Access Token
# ----------------------------------
def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
