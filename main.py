import asyncio

import numpy as np
from agents import Agent, Runner
from agents.realtime import RealtimeAgent, RealtimeRunner

import app_sounddevice as sd
from app_agents import query_creator_agent
from app_sounddevice import player, record_audio_chunk
from guardrails import hide_salary_guardrail
from tools import run_query

database_agent = Agent(
    name="database-agent",
    instructions="Query the database for the most recent data as per the user's request",
    model="gpt-4.1-mini",
    tools=[
        run_query,
        query_creator_agent.as_tool(
            tool_name="query-creator-agent",
            tool_description="Create a query to get the data from the database as per the user's request",
        )
    ],
    output_guardrails=[hide_salary_guardrail],
)


async def main():
    # output = await Runner.run(database_agent, "What is the name of software engineer employee ?")
    runner = RealtimeRunner(
        starting_agent=database_agent,
        config={
            "model_settings": {
                "model_name": "gpt-4o-realtime-preview",
                "voice": "alloy",
                "modalities": ["text", "audio"],
            }
        }
    )

    session = await runner.run()

    async with session:
        async def session_event():
            # The agent will stream back audio in real-time (not shown in this example)
            # Listen for events from the session
            async for event in session:
                if event.type == "audio":
                    audio = np.frombuffer(event.audio.data, dtype=np.int16)
                    player.write(audio)
                if event.type == "response.audio_transcript.done":
                    print(f"Assistant: {event.transcript}")
                elif event.type == "conversation.item.input_audio_transcription.completed":
                    print(f"User: {event.transcript}")

        # Start session events in background
        session_task = asyncio.create_task(session_event())

        try:
            while True:
                # Record audio in chunks and send to session
                print("\n🎤 Speak now...")
                audio_chunk = await record_audio_chunk(duration=5)

                # Send audio to session
                await session.send_audio(audio_chunk)

                # Check if session wants to exit
                if session_task.done():
                    exit_signal = await session_task
                    if exit_signal:
                        break

                # Small delay to prevent overwhelming the session
                await asyncio.sleep(0.1)

        except KeyboardInterrupt:
            print("\n🛑 Interrupted by user")
        finally:
            # Cancel session task if still running
            if not session_task.done():
                session_task.cancel()
            print("👋 Conversation ended. Goodbye!")


if __name__ == "__main__":
    asyncio.run(main())
