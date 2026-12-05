# src/ai/retrieval.py
"""RAG: embed incidents, store vectors, recall similar past incidents."""
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from sqlalchemy import select

from src.db.models import Incident, MemoryApproval, Report
from src.db.database import SessionLocal   # <-- match YOUR session factory

# Gemini's free embedding model — 768 dims. Generation is Groq; embeddings are
# Gemini. Different providers for different jobs — that's fine, that's the point.
_embedder = GoogleGenerativeAIEmbeddings(
    model="models/gemini-embedding-001",   # text-embedding-004 is retired -> 404 NotFound
    output_dimensionality=768,             # pin to 768 so it matches your Vector(768) column
)




def embed_text(text: str) -> list[float]:
    """Turn a piece of text into a 768-number vector capturing its meaning."""
    return _embedder.embed_query(text)


def recall_similar(summary_text: str, *, owner_id: int, k: int = 3, threshold: float = 0.4) -> list[dict]:
    """Return up to k past report contents whose incident sounded most like this one."""
    query_vector = embed_text(summary_text)
    with SessionLocal() as db:
        distance_expr = Report.embedding.cosine_distance(query_vector)
        rows = db.execute(
            select(Report)
            .join(Incident, Incident.id == Report.incident_id)
            .join(MemoryApproval, MemoryApproval.report_id == Report.id)
            .where(Incident.user_id == owner_id)
            .where(Report.embedding.is_not(None))   # skip un-embedded old rows
            .where(distance_expr < threshold)       # filter out unrelated entries
            .order_by(distance_expr)  # <=> operator
            .limit(k)
        ).scalars().all()
        return [{"id": r.incident_id, "summary": r.summary} for r in rows]   # r.summary is the Text column — a real string
