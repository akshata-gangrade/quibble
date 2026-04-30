import uuid
from datetime import datetime

def user_model(user):
    return {
        "user_id": str(uuid.uuid4()),
        "name": user.name,
        "username": user.username,
        "email": user.email,
        "password": user.password,  # will be hashed before calling
        "followers": [],
        "following": [],
        "created_at": datetime.utcnow()
    }