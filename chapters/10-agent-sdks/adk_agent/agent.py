"""Agent with Google's Agent Development Kit (ADK) (chapter 10).

From the chapters/10-agent-sdks folder:  adk run adk_agent   or   adk web
Needs GEMINI_API_KEY and GEMINI_MODEL in .env.
"""
import os

from dotenv import load_dotenv
from google.adk import Agent

load_dotenv()


def count_words(text: str) -> dict:
    """Counts the words in a text.

    Args:
        text: The text to measure.

    Returns:
        A dictionary with the number of words.
    """
    return {"words": len(text.split())}


root_agent = Agent(
    name="editorial_assistant",
    model=os.environ.get("GEMINI_MODEL", "gemini-3.6-flash"),
    instruction=("You help review texts. Use count_words when asked for a length. "
                 "Answer in the language of the request."),
    tools=[count_words],
)
