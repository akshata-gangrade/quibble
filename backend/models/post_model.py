import uuid
from datetime import datetime

def post_model(post, user_id):
    return {
        "post_id": str(uuid.uuid4()),
        "user_id": user_id,
        "content": post.content,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow()
    }