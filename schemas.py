from pydantic import BaseModel

class ChatRequest(BaseModel):
    thread_id: str
    user_input: str

class ChatResponse(BaseModel):
    text: str

class ThreadResponse(BaseModel):
    thread_id: str
