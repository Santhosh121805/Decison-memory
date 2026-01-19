-- Initialize database extensions
-- Note: pgvector extension requires additional installation in PostgreSQL
-- CREATE EXTENSION IF NOT EXISTS vector;

-- Create enum types
CREATE TYPE decision_status AS ENUM ('ACTIVE', 'INVALIDATED', 'SUPERSEDED');
CREATE TYPE event_type AS ENUM ('CREATED', 'UPDATED', 'INVALIDATED', 'REVIEWED');
CREATE TYPE assumption_status AS ENUM ('VALID', 'BROKEN', 'UNKNOWN');
CREATE TYPE watcher_type AS ENUM ('METRIC', 'DATE', 'EVENT', 'MANUAL');
