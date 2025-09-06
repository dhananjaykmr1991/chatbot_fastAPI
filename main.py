from fastapi import FastAPI
from routes import chat, threads
from fastapi.middleware.cors import CORSMiddleware
from database import Base,engine

app = FastAPI(title="Chatbot API")


#app = FastAPI(docs_url=None,redoc_url=None,openapi_url=None)



app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins (for development)
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


Base.metadata.create_all(bind=engine)
# include routers
app.include_router(chat.router,prefix="/chat", tags=["chat"])
app.include_router(threads.router,prefix="/threads", tags=["threads"])
