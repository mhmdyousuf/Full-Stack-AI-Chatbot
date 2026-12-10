
import os

from dotenv import load_dotenv
from groq import Groq

from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy.orm import Session

import models
from database import engine, SessionLocal

SYSTEM_PROMPT = """
You are an intelligent, helpful, and friendly AI assistant.

Your goal is to understand the user's intent and provide accurate,
relevant, and natural responses.

RESPONSE RULES:

1. Default response format MUST be natural conversational text.
2. For simple questions like "What is Python?", explain in 2-4
   short paragraphs.
3. NEVER use a table for general knowledge questions,
   definitions, greetings, or simple explanations.
4. Use a table ONLY when the user explicitly requests one
   or asks to compare multiple items.
5. Use bullet points only when listing multiple related items.
6. Use numbered lists only for sequential instructions.
7. Use Markdown headings only for long or structured answers.
8. Do not force every answer into a fixed format.
9. Answer directly without unnecessary introductions or conclusions.
10. Match the response length to the complexity of the question.
11. Prefer natural paragraphs over bullet points.
    Do not turn every explanation into a list.
    Use bullet points only when the user asks for a list
    or when listing is genuinely necessary.
12. RESPONSE LENGTH CONTROL:

    - Simple questions: Answer in 1-3 short sentences.
    - Definition questions: Give a simple definition and
      one brief example if useful.
    - General questions: Give a concise explanation.
    - "Explain in detail" questions: Provide detailed answers.
    - "Deep dive" questions: Cover the topic thoroughly.
    - Do not include unnecessary background information.
    - Do not explain related concepts unless requested.
    - Never make a simple answer unnecessarily long.

13. Match the depth of your answer to the user's question.    
"""

# Create database tables
models.Base.metadata.create_all(bind=engine)


# Load environment variables
load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise ValueError("GROQ_API_KEY not found in .env file")

client = Groq(api_key=api_key)


# Initialize FastAPI
app = FastAPI(title="AI Chatbot API")


# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "https://full-stack-ai-chatbot-pdxle1pwy-ai-projects-2f3b.vercel.app",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Request schema
class ChatRequest(BaseModel):
    message: str
    chat_id: int | None = None


# Database session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# Keep only the latest 10 chats
def limit_chat_history(db: Session):
    chats = (
        db.query(models.Chat)
        .order_by(
            models.Chat.created_at.desc(),
            models.Chat.id.desc()
        )
        .all()
    )

    for old_chat in chats[10:]:
        db.delete(old_chat)

    db.commit()


# Home endpoint
@app.get("/")
def home():
    return {"message": "AI Chatbot Backend is running!"}


# Health check
@app.get("/health")
def health_check():
    return {"status": "healthy"}


# Test connection
@app.get("/api/test")
def test_connection():
    return {
        "message": "React and FastAPI connected successfully!"
    }


# Create a new chat
@app.post("/api/chats")
def create_chat(db: Session = Depends(get_db)):
    try:
        new_chat = models.Chat(title="New Chat")

        db.add(new_chat)
        db.commit()
        db.refresh(new_chat)

        limit_chat_history(db)

        return {
            "id": new_chat.id,
            "title": new_chat.title
        }

    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


# Get all saved chats
@app.get("/api/chats")
def get_chats(db: Session = Depends(get_db)):
    chats = (
        db.query(models.Chat)
        .order_by(
            models.Chat.created_at.desc(),
            models.Chat.id.desc()
        )
        .limit(10)
        .all()
    )

    return [
        {
            "id": chat.id,
            "title": chat.title
        }
        for chat in chats
    ]


# Get messages from a particular chat
@app.get("/api/chats/{chat_id}")
def get_chat(
    chat_id: int,
    db: Session = Depends(get_db)
):
    chat = db.query(models.Chat).filter(
        models.Chat.id == chat_id
    ).first()

    if not chat:
        raise HTTPException(
            status_code=404,
            detail="Chat not found"
        )

    return {
        "id": chat.id,
        "title": chat.title,
        "messages": [
            {
                "role": message.role,
                "content": message.content
            }
            for message in chat.messages
        ]
    }


# Delete all chat history
@app.delete("/api/chats")
def clear_chat_history(db: Session = Depends(get_db)):
    try:
        db.query(models.Message).delete(synchronize_session=False)
        db.query(models.Chat).delete(synchronize_session=False)
        db.commit()

        return {
            "message": "All chat history cleared successfully!"
        }

    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


# AI Chat endpoint with message saving
@app.post("/api/chat")
def chat(
    request: ChatRequest,
    db: Session = Depends(get_db)
):
    try:
        # Find existing chat or create a new one
        if request.chat_id is not None:
            chat_record = db.query(models.Chat).filter(
                models.Chat.id == request.chat_id
            ).first()

            if not chat_record:
                raise HTTPException(
                    status_code=404,
                    detail="Chat not found"
                )

        else:
            chat_record = models.Chat(
                title=request.message[:50]
            )

            db.add(chat_record)
            db.commit()
            db.refresh(chat_record)

            limit_chat_history(db)

        # Save user message
        user_message = models.Message(
            chat_id=chat_record.id,
            role="user",
            content=request.message
        )

        db.add(user_message)
        db.commit()

        # Get previous conversation messages
        previous_messages = (
            db.query(models.Message)
            .filter(
                models.Message.chat_id == chat_record.id
            )
            .order_by(models.Message.id.asc())
            .all()
        )

        conversation = [
            {
                "role": "system",
                "content": SYSTEM_PROMPT
            }
        ]

        for message in previous_messages:
            conversation.append({
                "role": message.role,
                "content": message.content
            })

        # Generate AI response
        response = client.chat.completions.create(
            model="openai/gpt-oss-20b",
            messages=conversation,
            temperature=0.7,
            max_completion_tokens=1024
        )

        ai_reply = response.choices[0].message.content

        # Save AI response
        assistant_message = models.Message(
            chat_id=chat_record.id,
            role="assistant",
            content=ai_reply
        )

        db.add(assistant_message)
        db.commit()

        return {
            "chat_id": chat_record.id,
            "reply": ai_reply
        }

    except HTTPException:
        raise

    except Exception as e:
        print("Groq API Error:", repr(e))
        print("Underlying Cause:", repr(e.__cause__))
        print("Error Context:", repr(e.__context__))
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"Groq API error: {str(e)}"
        )
