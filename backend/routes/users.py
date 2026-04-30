from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from database.db import users_collection
from utils.jwt_handler import decode_token
from schemas.user_schema import UserUpdate

router = APIRouter()

# 🔹 Security setup
security = HTTPBearer()


# 🔹 Get current user from JWT token
def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    try:
        token = credentials.credentials
        payload = decode_token(token)
        return payload["user_id"]
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token"
        )


# 🔹 GET USER PROFILE
@router.get("/{user_id}")
def get_user(user_id: str):
    user = users_collection.find_one(
        {"user_id": user_id},
        {"_id": 0, "password": 0}
    )

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    return user


# 🔹 UPDATE USER PROFILE (FIXED VERSION)
@router.put("/update")
def update_user(
    data: UserUpdate,
    current_user_id: str = Depends(get_current_user)
):
    # Remove None values (only update provided fields)
    update_data = {
        k: v for k, v in data.dict().items() if v is not None
    }

    if not update_data:
        raise HTTPException(
            status_code=400,
            detail="No data provided for update"
        )

    result = users_collection.update_one(
        {"user_id": current_user_id},
        {"$set": update_data}
    )

    if result.matched_count == 0:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    return {
        "message": "User updated successfully"
    }

@router.post("/follow/{target_id}")
def follow(target_id: str, token: str):
    user_id = get_current_user(token)

    users_collection.update_one(
        {"user_id": user_id},
        {"$addToSet": {"following": target_id}}
    )
    users_collection.update_one(
        {"user_id": target_id},
        {"$addToSet": {"followers": user_id}}
    )

    return {"msg": "Followed"}

@router.post("/unfollow/{target_id}")
def unfollow(target_id: str, token: str):
    user_id = get_current_user(token)

    users_collection.update_one(
        {"user_id": user_id},
        {"$pull": {"following": target_id}}
    )
    users_collection.update_one(
        {"user_id": target_id},
        {"$pull": {"followers": user_id}}
    )

    return {"msg": "Unfollowed"}