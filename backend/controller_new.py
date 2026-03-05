from fastapi import APIRouter, Query, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
import base64

from database import get_db
from models import Chat, Message
from schemas import (
    ChatCreate, ChatResponse, ChatListResponse, ChatUpdate,
    MessageResponse, GenerateRequest
)
from services import retrieve_images_service, generate_image_service

router = APIRouter()

# ==================== CHAT ENDPOINTS ====================

@router.post("/chats", response_model=ChatResponse)
async def create_chat(chat: ChatCreate, db: Session = Depends(get_db)):
    """Create a new chat"""
    db_chat = Chat(title=chat.title)
    db.add(db_chat)
    db.commit()
    db.refresh(db_chat)
    return db_chat


@router.get("/chats", response_model=List[ChatListResponse])
async def list_chats(db: Session = Depends(get_db)):
    """Get all chats with message count"""
    chats = db.query(Chat).order_by(Chat.updated_at.desc()).all()
    
    result = []
    for chat in chats:
        result.append({
            "id": chat.id,
            "title": chat.title,
            "created_at": chat.created_at,
            "updated_at": chat.updated_at,
            "message_count": len(chat.messages)
        })
    
    return result


@router.get("/chats/{chat_id}", response_model=ChatResponse)
async def get_chat(chat_id: int, db: Session = Depends(get_db)):
    """Get a specific chat with all messages"""
    chat = db.query(Chat).filter(Chat.id == chat_id).first()
    if not chat:
        raise HTTPException(status_code=404, detail="Chat not found")
    return chat


@router.patch("/chats/{chat_id}", response_model=ChatResponse)
async def update_chat(chat_id: int, chat_update: ChatUpdate, db: Session = Depends(get_db)):
    """Update chat title"""
    chat = db.query(Chat).filter(Chat.id == chat_id).first()
    if not chat:
        raise HTTPException(status_code=404, detail="Chat not found")
    
    if chat_update.title:
        chat.title = chat_update.title
    
    db.commit()
    db.refresh(chat)
    return chat


@router.delete("/chats/{chat_id}")
async def delete_chat(chat_id: int, db: Session = Depends(get_db)):
    """Delete a chat and all its messages"""
    chat = db.query(Chat).filter(Chat.id == chat_id).first()
    if not chat:
        raise HTTPException(status_code=404, detail="Chat not found")
    
    db.delete(chat)
    db.commit()
    return {"message": "Chat deleted successfully"}


# ==================== MESSAGE ENDPOINTS ====================

@router.get("/chats/{chat_id}/messages", response_model=List[MessageResponse])
async def get_messages(chat_id: int, db: Session = Depends(get_db)):
    """Get all messages for a chat"""
    chat = db.query(Chat).filter(Chat.id == chat_id).first()
    if not chat:
        raise HTTPException(status_code=404, detail="Chat not found")
    
    return chat.messages


# ==================== GENERATION ENDPOINTS ====================

@router.post("/generate")
async def generate_image(req: GenerateRequest, db: Session = Depends(get_db)):
    """Generate image and optionally save to chat"""
    
    # Generate the image
    image_bytes = generate_image_service(req.prompt)
    encoded = base64.b64encode(image_bytes).decode("utf-8")
    
    # If chat_id provided, save the conversation
    if req.chat_id:
        chat = db.query(Chat).filter(Chat.id == req.chat_id).first()
        if not chat:
            raise HTTPException(status_code=404, detail="Chat not found")
        
        # Save user message
        user_message = Message(
            chat_id=req.chat_id,
            role="user",
            content=req.prompt
        )
        db.add(user_message)
        
        # Save assistant message with image
        assistant_message = Message(
            chat_id=req.chat_id,
            role="assistant",
            content="Generated image",
            image_data=encoded
        )
        db.add(assistant_message)
        
        db.commit()
    
    return {
        "image": encoded,
        "message": "Image generated successfully"
    }


# ==================== IMAGE RETRIEVAL ====================

@router.get("/retrieve")
async def retrieve_images(query: str = Query(..., description="Text query")):
    """Retrieve similar images based on text query"""
    return retrieve_images_service(query)
