"""
Teams Bot HTTP Server.
Run this file to start the bot endpoint on port 3978.

Usage:
    python bot_server.py

Then expose with ngrok:
    ngrok http 3978

Register the bot at: https://dev.botframework.com
Set messaging endpoint to: https://<ngrok-url>/api/messages
"""

import asyncio
import logging
from aiohttp import web
from aiohttp.web import Request, Response

from botbuilder.core import BotFrameworkAdapterSettings, BotFrameworkAdapter
from botbuilder.schema import Activity

from config import TEAMS_APP_ID, TEAMS_APP_PASSWORD, BOT_PORT
from bot.teams_bot import InsightsBot
from retrieval.hybrid_retriever import load_retriever
from graph import run_query

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

settings = BotFrameworkAdapterSettings(TEAMS_APP_ID, TEAMS_APP_PASSWORD)
adapter = BotFrameworkAdapter(settings)

retriever = load_retriever()

def agent_runner(query: str):
    return run_query(query, retriever)

bot = InsightsBot(agent_runner)


async def messages(req: Request) -> Response:
    if "application/json" not in req.headers.get("Content-Type", ""):
        return Response(status=415, text="Unsupported Media Type")

    body = await req.json()
    activity = Activity().deserialize(body)
    auth_header = req.headers.get("Authorization", "")

    try:
        response = await adapter.process_activity(activity, auth_header, bot.on_turn)
        if response:
            return web.json_response(data=response.body, status=response.status)
        return Response(status=201)
    except Exception as e:
        logger.error(f"Error processing activity: {e}")
        return Response(status=500, text=str(e))


app = web.Application()
app.router.add_post("/api/messages", messages)

if __name__ == "__main__":
    logger.info(f"Starting Teams bot server on port {BOT_PORT}")
    logger.info("Reminder: use ngrok to expose this endpoint for Teams registration")
    web.run_app(app, host="localhost", port=BOT_PORT)
