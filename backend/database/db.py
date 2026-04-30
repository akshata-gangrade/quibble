from pymongo import MongoClient
from config.config import settings

# 🔹 Create MongoDB client using Atlas URI
try:
    client = MongoClient(settings.MONGO_URI)
    
    # Test connection
    client.admin.command("ping")
    print("✅ Connected to MongoDB Atlas")

except Exception as e:
    print("❌ MongoDB connection failed:", e)
    raise e


# 🔹 Database
db = client["social_app"]


# 🔹 Collections
users_collection = db["users"]
posts_collection = db["posts"]