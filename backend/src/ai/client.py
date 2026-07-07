# src/ai/client.py
"""Creates the LangChain ChatModels for Google Gemini, Groq, and GitHub Models.

This file exposes multiple specialized models that downstream agents can select
depending on their specific reasoning, context size, and coding requirements.
"""

import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_groq import ChatGroq
from langchain_openai import ChatOpenAI

load_dotenv()

# --- Validate API Keys ---
if not os.getenv("GROQ_API_KEY"):
    raise RuntimeError("GROQ_API_KEY is not set in .env")
if not os.getenv("GEMINI_API_KEY"):
    raise RuntimeError("GEMINI_API_KEY is not set in .env")
if not os.getenv("GITHUB_TOKEN"):
    raise RuntimeError("GITHUB_TOKEN is not set in .env")

# --- Model 1: Google Gemini 3.5 Flash (Log Analyzer) ---
gemini_flash = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash",
    google_api_key=os.getenv("GEMINI_API_KEY"),
    temperature=0.1,
)

# --- Model 2: Google Gemini 3.5 Pro (Alternative Reasoning) ---
gemini_pro = ChatGoogleGenerativeAI(
    model="gemini-3.5-pro",
    google_api_key=os.getenv("GEMINI_API_KEY"),
    temperature=0.1,
)

# --- Model 3: Groq Llama 3.1 8B (Sub-second Helper tasks) ---
groq_llama_8b = ChatGroq(
    model="llama-3.1-8b-instant",
    groq_api_key=os.getenv("GROQ_API_KEY"),
    temperature=0.1,
)

# --- Model 4: Groq Llama 3.3 70B (High-quality Text Synthesis) ---
groq_llama_70b = ChatGroq(
    model="llama-3.3-70b-versatile",
    groq_api_key=os.getenv("GROQ_API_KEY"),
    temperature=0.1,
)

# --- Model 5: GitHub Models GPT-4o (Coding & RCA) ---
github_gpt4o = ChatOpenAI(
    model="gpt-4o",
    api_key=os.getenv("GITHUB_TOKEN"),
    base_url="https://models.inference.ai.azure.com",
    temperature=0.1,
)

# Fallback/Default model for backward compatibility
llm = groq_llama_8b
