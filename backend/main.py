from fastapi import FastAPI
from routes import auth, users, posts

app = FastAPI()

app.include_router(auth.router, prefix="/auth")
app.include_router(users.router, prefix="/users")
app.include_router(posts.router, prefix="/posts")

@app.get("/")
def root():
    return {"message": "API running"}