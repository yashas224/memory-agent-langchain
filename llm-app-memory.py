from dotenv import load_dotenv
from langchain_core.chat_history import BaseChatMessageHistory
from langchain_core.messages import AIMessage, BaseMessage
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.runnables.history import RunnableWithMessageHistory
from langchain_groq import ChatGroq
from langchain_openai import ChatOpenAI
from pydantic import BaseModel, Field
from collections.abc import Sequence
from fastapi import FastAPI
from langserve import add_routes
from langchain_core.messages.utils import trim_messages
from langchain_core.runnables import RunnablePassthrough
app = FastAPI()

load_dotenv()


llm = ChatGroq(
    model="qwen/qwen3.6-27b",
    temperature=0,
    max_tokens=None,
    reasoning_format="parsed",
    timeout=None,
    max_retries=2,
)
trim=  trim_messages(
     max_tokens=500,
    strategy="last",
    token_counter=llm,
    start_on="human",
    include_system=True
    )

trim.invoke
# Message History storage
message_history_storage= {}

class InMemoryHistory(BaseChatMessageHistory,BaseModel):
    messages: list[BaseMessage] = Field(default_factory=list)

    def add_messages(self, messages: Sequence[BaseMessage]) -> None:
           self.messages.extend(messages)

    def clear(self) -> None:
          self.messages=[]



def get_session_message(session_id:str) -> BaseChatMessageHistory:
    if session_id not in message_history_storage:
        history=InMemoryHistory()
        message_history_storage[session_id]=history

    return message_history_storage[session_id]

    
    



chat_prompt=  ChatPromptTemplate.from_messages(
    [
        ("system", "You are an AI assistant named 'Memory Agent' that answers user Questions based on your existing knowledge  "),
        MessagesPlaceholder(variable_name="history_messages"),
        ("human", "{input}"),
    ]
)

trimmer_runnable=  RunnablePassthrough.assign(
        history_messages=lambda x: trim.invoke(x["history_messages"])
)
chain =trimmer_runnable |  chat_prompt | llm



history_chain = RunnableWithMessageHistory(
    chain,
    get_session_message ,
    input_messages_key="input",
    history_messages_key="history_messages"
)

response= history_chain.invoke(
     {
          "input" :"Hello Whats my name ",
     },
     config={"configurable": {"session_id": "foo"}}
)
print(response)


add_routes(app=app,runnable=history_chain,path="/chat")


@app.get("/health")
async def health():
     return "Memory Based LLM App healthy"



