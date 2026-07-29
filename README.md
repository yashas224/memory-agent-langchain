# Memory-Based LLM App

This project is a small FastAPI app that wraps a LangChain chat model with per-session memory. The assistant can remember prior messages in the same session, trim older context to stay within token limits, and expose the chat endpoint through LangServe.

## What this app does

The app creates a chat assistant called Memory Agent that:
- uses Groq as the LLM backend
- keeps conversation history per session
- trims old messages so prompts stay small
- exposes the chat chain as an API
- provides a simple health check endpoint


## Demo
[Watch the demo Video](assets/demo-memory.mp4)

## Main components in llm-app-memory.py


### 1. Language model setup
The assistant uses `ChatGroq` with:
- model: `qwen/qwen3.6-27b`
- temperature: `0`
- retry and timeout settings

This is the model that generates responses.

### 2. Message trimming
The app uses `trim_messages(...)` to keep only the most recent conversation context. This prevents the prompt from growing too large and helps the model stay focused on the latest discussion.

### 3. In-memory chat history store
`message_history_storage = {}` acts as a simple session store.

`InMemoryHistory` implements `BaseChatMessageHistory` and stores messages in memory for each session. It includes:
- `messages` list
- `add_messages(...)`
- `clear()`

### 4. Session history lookup
`get_session_message(session_id)` returns the history object for a given session. If the session does not exist yet, it creates a new one.

### 5. Prompt template
`ChatPromptTemplate.from_messages(...)` defines the assistant behavior:
- a system instruction
- previous history via `MessagesPlaceholder`
- the current user input

### 6. Runnable pipeline
`RunnablePassthrough.assign(...)` trims the history before sending it to the model.

Then the chain is built like this:
- trimmed history
- prompt template
- LLM

### 7. Memory-enabled chain
`RunnableWithMessageHistory(...)` connects the runnable chain to the session history function. This is what gives the assistant memory across messages in the same session.


## Run commands

The project notes these commands:
- `uv run fastapi dev llm-app-memory.py`
- `uv run streamlit run streamlit-app.py`
