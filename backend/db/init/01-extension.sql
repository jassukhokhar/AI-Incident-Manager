-- Runs automatically on first DB init (empty volume).
-- Makes the pgvector type available before the app creates tables.
CREATE EXTENSION IF NOT EXISTS vector;
