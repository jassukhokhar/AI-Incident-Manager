# src/ai/client.py
"""Creates the LangChain ChatModel. Provider: Groq (free, fast, tool-calling).

Only THIS file knows which provider we use. Because everything downstream
(analyzer, agents, graph) imports `llm` from here, swapping providers is a
one-file change — the payoff of the LangChain abstraction from Phase 12.
"""

import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq

load_dotenv()

# A free Groq model that supports TOOL CALLING (required by with_structured_output).
MODEL = "llama-3.3-70b-versatile"

_api_key = os.getenv("GROQ_API_KEY")
if not _api_key:
    raise RuntimeError("GROQ_API_KEY is not set in .env")

# One shared LLM instance for the whole app.
# ChatGroq reads GROQ_API_KEY from the environment automatically.
llm = ChatGroq(
    model=MODEL,
    temperature=0.1,     # low = stable, analytical answers
    max_tokens=2048,     # generous budget so structured JSON never truncates
)
