from fastapi import APIRouter, HTTPException, status
from database.db import posts_collection
from schemas.post_schema import PostCreate, PostUpdate
from utils.jwt_handler import decode_token
from models.post_model import post_model
from datetime import datetime

router = APIRouter()


# 🔹 Helper: Get current user from token
def get_current_user(token: str):
    try:
        payload = decode_token(token)
        return payload["user_id"]
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token"
        )


# 🔹 CREATE POST
@router.post("/", status_code=status.HTTP_201_CREATED)
def create_post(post: PostCreate, token: str):
    user_id = get_current_user(token)

    new_post = post_model(post, user_id)

    posts_collection.insert_one(new_post)

    return {
        "message": "Post created successfully",
        "post_id": new_post["post_id"]
    }


# 🔹 GET ALL POSTS (FEED)
@router.get("/")
def get_posts():
    posts = list(posts_collection.find({}, {"_id": 0}))
    return {
        "total": len(posts),
        "posts": posts
    }


# 🔹 GET POSTS BY USER
@router.get("/user/{user_id}")
def get_user_posts(user_id: str):
    posts = list(posts_collection.find({"user_id": user_id}, {"_id": 0}))

    return {
        "total": len(posts),
        "posts": posts
    }


# 🔹 UPDATE POST
@router.put("/{post_id}")
def update_post(post_id: str, data: PostUpdate, token: str):
    user_id = get_current_user(token)

    result = posts_collection.update_one(
        {"post_id": post_id, "user_id": user_id},
        {
            "$set": {
                "content": data.content,
                "updated_at": datetime.utcnow()
            }
        }
    )

    if result.matched_count == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found or not authorized"
        )

    return {"message": "Post updated successfully"}


# 🔹 DELETE POST
@router.delete("/{post_id}")
def delete_post(post_id: str, token: str):
    user_id = get_current_user(token)

    result = posts_collection.delete_one(
        {"post_id": post_id, "user_id": user_id}
    )

    if result.deleted_count == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found or not authorized"
        )

    return {"message": "Post deleted successfully"}