"""
Microsoft Teams Bot using Bot Framework SDK (Python).
Receives messages via POST /api/messages, routes through LangGraph.

To use:
1. Register an Azure Bot at https://dev.botframework.com (free tier)
2. Fill in TEAMS_APP_ID and TEAMS_APP_PASSWORD in .env
3. Run: python bot_server.py
4. Use ngrok: ngrok http 3978
5. Set messaging endpoint in Azure: https://<ngrok-url>/api/messages
"""

import logging
from botbuilder.core import ActivityHandler, TurnContext, MessageFactory
from botbuilder.schema import Activity

logger = logging.getLogger(__name__)


class InsightsBot(ActivityHandler):
    """Teams bot that routes messages through the LangGraph agent system."""

    def __init__(self, agent_runner):
        """
        Args:
            agent_runner: Callable (query: str) -> AgentState
        """
        super().__init__()
        self.agent_runner = agent_runner

    async def on_message_activity(self, turn_context: TurnContext):
        query = turn_context.activity.text
        if not query or not query.strip():
            await turn_context.send_activity(
                MessageFactory.text("Please send me a question or request.")
            )
            return

        query = query.strip()
        logger.info(f"Teams message received: {query}")

        await turn_context.send_activity(
            MessageFactory.text("Processing your request... (this may take a moment)")
        )

        try:
            result = self.agent_runner(query)
            answer = result.get("answer", "No answer generated.")

            response_text = answer
            if result.get("file_path"):
                response_text += f"\n\n📄 Report saved to: {result['file_path']}"

            if result.get("sources"):
                response_text += "\n\n**Sources:**"
                for s in result["sources"][:3]:
                    response_text += f"\n• {s.get('source', '')} — Page {s.get('page', '?')}"

        except Exception as e:
            logger.error(f"Agent error: {e}")
            response_text = f"Sorry, I encountered an error: {str(e)}"

        await turn_context.send_activity(MessageFactory.text(response_text))

    async def on_members_added_activity(self, members_added, turn_context: TurnContext):
        for member in members_added:
            if member.id != turn_context.activity.recipient.id:
                await turn_context.send_activity(
                    MessageFactory.text(
                        "Hello! I'm your Local Insights Bot.\n\n"
                        "You can ask me:\n"
                        "• Questions about your document\n"
                        "• Latest news on any topic\n"
                        "• To export a PDF report (e.g. 'Export a report on AI trends')"
                    )
                )
