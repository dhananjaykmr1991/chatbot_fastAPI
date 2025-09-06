from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from schemas import ThreadResponse
from models import Thread
from database import get_db
from chatbot import chatbot
from langchain_core.messages import HumanMessage, AIMessage, BaseMessage

router = APIRouter()



# ----------------- Routes -----------------
@router.post("", response_model=ThreadResponse)
def create_thread(db: Session = Depends(get_db)):
    """Create a new thread and store it in DB."""
    import uuid
    tid = str(uuid.uuid4())
    new_thread = Thread(thread_id=tid)
    db.add(new_thread)
    db.commit()
    db.refresh(new_thread)
    return ThreadResponse(thread_id=new_thread.thread_id)


@router.get("", response_model=list[ThreadResponse])
def list_threads(db: Session = Depends(get_db)):
    """List all threads, newest first."""
    threads = db.query(Thread).order_by(Thread.created_at.desc()).all()
    return [ThreadResponse(thread_id=t.thread_id) for t in threads]


@router.get("/{thread_id}")
def get_thread_state(thread_id: str):
    """
    Fetch stored messages for a thread from LangGraph checkpointer.
    Returns a list of {role, content}.
    """
    try:
        state = chatbot.get_state(config={"configurable": {"thread_id": thread_id}})
        msgs: list[BaseMessage] = state.values.get("messages", [])
        formatted = []
        for m in msgs:
            if isinstance(m, HumanMessage):
                role = "user"
            elif isinstance(m, AIMessage):
                role = "assistant"
            else:
                role = "system"
            formatted.append({"role": role, "content": m.content})
        return {"thread_id": thread_id, "messages": formatted}
    except Exception:
        raise HTTPException(status_code=404, detail="Thread not found or no messages yet")
