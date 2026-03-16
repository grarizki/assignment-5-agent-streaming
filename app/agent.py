import json
from typing import AsyncGenerator

from agents import Agent, Runner
from agents.stream_events import RawResponsesStreamEvent
from agents.extensions.memory.advanced_sqlite_session import AdvancedSQLiteSession
from openai.types.responses.response_text_delta_event import ResponseTextDeltaEvent

from .llm import llm_model
from .prompt import SYSTEM_PROMPT
from .tools import search_web


async def stream_trip_plan(message: str, session_id: str) -> AsyncGenerator[str, None]:
    agent = Agent(
        name="Trip Planner",
        instructions=SYSTEM_PROMPT,
        tools=[search_web],
        model=llm_model,
    )

    session = AdvancedSQLiteSession(
        session_id=session_id,
        db_path="sessions.db",
        create_tables=True,
    )

    result = Runner.run_streamed(agent, message, session=session)

    async for event in result.stream_events():
        if isinstance(event, RawResponsesStreamEvent):
            data = event.data
            if isinstance(data, ResponseTextDeltaEvent):
                chunk = json.dumps({"type": "text_delta", "delta": data.delta})
                yield f"data: {chunk}\n\n"

    yield "data: [DONE]\n\n"
