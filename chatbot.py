from langchain_ollama import ChatOllama
from langchain_core.messages import BaseMessage
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.checkpoint.postgres import PostgresSaver
from sqlalchemy import create_engine
from typing import TypedDict, Annotated, List
from config import settings
from psycopg import Connection


#checkpointer = PostgresSaver.from_conn_string(settings.database_url2)
connection = Connection.connect(settings.database_url2, autocommit=True)
checkpointer = PostgresSaver(conn=connection)
checkpointer.setup()

class ChatState(TypedDict):
    messages: Annotated[List[BaseMessage], add_messages]

llm = ChatOllama(
    model=settings.ollama_model,
    base_url=settings.ollama_base_url,
    streaming=True,
)

def chat_node(state: ChatState):
    response = llm.invoke(state["messages"])
    return {"messages": [response]}

graph = StateGraph(ChatState)
graph.add_node("chat_node", chat_node)
graph.add_edge(START, "chat_node")
graph.add_edge("chat_node", END)


chatbot = graph.compile(checkpointer=checkpointer)
