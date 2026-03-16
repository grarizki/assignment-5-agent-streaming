# Trip Planner Agent

A streaming trip planner powered by OpenAI Agents SDK, FastAPI, and Server-Sent Events (SSE). Ask it to plan any trip — it searches the web in real time and streams a day-by-day itinerary token by token.

## Stack

- **[uv](https://docs.astral.sh/uv/)** — package manager
- **FastAPI + uvicorn** — web server with SSE streaming
- **[openai-agents](https://github.com/openai/openai-agents-python)** — agentic loop and tool calling
- **LiteLLM** — model adapter (routes to OpenRouter)
- **Tavily** — web search tool
- **AdvancedSQLiteSession** — conversation memory across turns

## Setup

```bash
# 1. Install dependencies
uv sync

# 2. Configure API keys
cp .env.example .env
# Fill in OPENROUTER_API_KEY and TAVILY_API_KEY in .env

# 3. Run the server
uv run uvicorn app.main:app --reload --port 8000
```

Open [http://localhost:8000](http://localhost:8000) in your browser.

## Usage

Type a trip request like:

> Plan a 3-day trip to Kyoto in April
> Weekend getaway from Jakarta to Bali, budget under $500
> Family trip to Tokyo with kids, 5 days in July

The agent will announce its searches, call the web search tool, and stream a structured itinerary with morning/afternoon/evening breakdown and cost estimates.

Conversation memory is persisted per session (stored in `sessions.db`), so you can ask follow-up questions.

## Project Structure

```
app/
├── main.py      # FastAPI app, CORS, /chat SSE endpoint, serves chat.html
├── agent.py     # stream_trip_plan() — AsyncGenerator wrapping Runner.run_streamed()
├── tools.py     # @function_tool: search_web via Tavily
├── prompt.py    # Trip planner system prompt
└── llm.py       # LitellmModel config (OpenRouter)
chat.html        # Standalone SSE frontend (no bundler)
```

## How Streaming Works

```
User message
    └─▶ POST /chat
            └─▶ Runner.run_streamed(agent, message, session=session)
                    └─▶ .stream_events()
                            └─▶ RawResponsesStreamEvent
                                    └─▶ ResponseTextDeltaEvent
                                            └─▶ yield "data: {...}\n\n"
                                                        └─▶ fetch reader in browser
                                                                └─▶ append delta to DOM
```

The frontend uses `fetch` + `response.body.getReader()` instead of `EventSource` because `EventSource` does not support POST requests with a body.
