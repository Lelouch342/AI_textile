from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

# Message schemas
class MessageBase(BaseModel):
    role: str
    content: str
    image_data: Optional[str] = None

class MessageCreate(MessageBase):
    chat_id: int

class MessageResponse(MessageBase):
    id: int
    chat_id: int
    created_at: datetime

    class Config:
        from_attributes = True

# Chat schemas
class ChatBase(BaseModel):
    title: str

class ChatCreate(ChatBase):
    pass

class ChatUpdate(BaseModel):
    title: Optional[str] = None

class ChatResponse(ChatBase):
    id: int
    created_at: datetime
    updated_at: datetime
    messages: List[MessageResponse] = []

    class Config:
        from_attributes = True

class ChatListResponse(ChatBase):
    id: int
    created_at: datetime
    updated_at: datetime
    message_count: int

    class Config:
        from_attributes = True

# Generation request
class GenerateRequest(BaseModel):
    prompt: str
    chat_id: Optional[int] = None
