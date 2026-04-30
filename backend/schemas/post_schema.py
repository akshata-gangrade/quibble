from pydantic import BaseModel

class PostCreate(BaseModel):
    content: str

class PostUpdate(BaseModel):
    content: str