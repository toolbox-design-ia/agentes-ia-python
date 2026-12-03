"""Agent with the OpenAI Agents SDK: own tool, session and input guardrail (chapter 10).

Usage: python openai_agents_demo.py
Needs OPENAI_API_KEY and OPENAI_MODEL in .env.
"""
import os

from agents import (Agent, GuardrailFunctionOutput, Runner, SQLiteSession,
                    function_tool, input_guardrail)
from dotenv import load_dotenv

load_dotenv()


@function_tool
def count_words(text: str) -> int:
    """Counts the words in a text."""
    return len(text.split())


@input_guardrail
async def no_personal_data(ctx, agent, user_input) -> GuardrailFunctionOutput:
    """Stops the run if the request contains something that looks like a card number."""
    text = user_input if isinstance(user_input, str) else str(user_input)
    digits = sum(c.isdigit() for c in text)
    return GuardrailFunctionOutput(output_info={"digits": digits}, tripwire_triggered=digits >= 13)


assistant = Agent(
    name="Editorial assistant",
    instructions=("You help review texts. Use count_words when asked for a length. "
                  "Answer in the language of the request."),
    model=os.environ["OPENAI_MODEL"],
    tools=[count_words],
    input_guardrails=[no_personal_data],
)

if __name__ == "__main__":
    session = SQLiteSession("review-001", "sessions.db")
    result = Runner.run_sync(assistant, "How many words are in 'The agent reads and answers'?", session=session)
    print(result.final_output)
    result = Runner.run_sync(assistant, "And if I add three more words?", session=session)
    print(result.final_output)
