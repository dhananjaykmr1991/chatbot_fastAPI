from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from schemas import ChatRequest, ChatResponse
from chatbot import chatbot
from langchain_core.messages import HumanMessage, AIMessage
import json

router = APIRouter()

@router.post("/invoke", response_model=ChatResponse)
def chat_invoke(req: ChatRequest):
    if not req.user_input.strip():
        raise HTTPException(400, "Empty input")
    res = chatbot.invoke(
        {"messages": [HumanMessage(content=req.user_input)]},
        config={"configurable": {"thread_id": req.thread_id}},
    )
    return ChatResponse(text=res["messages"][-1].content)

@router.post("/stream")
def chat_stream(req: ChatRequest):
    if not req.user_input.strip():
        raise HTTPException(400, "Empty input")

    async def event_gen():
        final_text = ""
        for chunk, _ in chatbot.stream(
            {"messages": [HumanMessage(content=req.user_input)]},
            config={"configurable": {"thread_id": req.thread_id}},
            stream_mode="messages",
        ):
            
            text = chunk.content or ""
            if chunk.content:
                final_text += text
                yield f"data: {json.dumps({'delta': text})}\n\n".encode()


        yield b"data: {\"done\": true}\n\n"

    return StreamingResponse(event_gen(), media_type="text/event-stream")
