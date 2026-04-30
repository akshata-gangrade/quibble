from fastapi import APIRouter, HTTPException, status
from schemas.user_schema import UserRegister, UserLogin
from database.db import users_collection
from utils.hashing import hash_password, verify_password
from utils.jwt_handler import create_token
from models.user_model import user_model

router = APIRouter()


# 🔹 REGISTER
@router.post("/register")
def register(user: UserRegister):
    
    # Check if email already exists
    if users_collection.find_one({"email": user.email}):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Check if username already exists
    if users_collection.find_one({"username": user.username}):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already taken"
        )

    # Create user using model
    new_user = user_model(user)

    # Hash password BEFORE storing
    new_user["password"] = hash_password(user.password)

    # Insert into DB
    users_collection.insert_one(new_user)

    return {
        "message": "User registered successfully",
        "user_id": new_user["user_id"]
    }


# 🔹 LOGIN
@router.post("/login")
def login(user: UserLogin):

    # Find user by email
    db_user = users_collection.find_one({"email": user.email})

    if not db_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    # Verify password
    if not verify_password(user.password, db_user["password"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials"
        )

    # Create JWT token
    token = create_token({
        "user_id": db_user["user_id"]
    })

    return {
        "access_token": token,
        "token_type": "bearer"
    }