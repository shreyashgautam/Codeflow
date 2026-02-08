"""
Database schema for codebase evolution analysis.
Designed for efficient querying of temporal evolution patterns.
"""

SCHEMA_VERSION = 1

# SQL schema for software evolution analysis
SCHEMA_SQL = """
-- Repository metadata
CREATE TABLE IF NOT EXISTS repositories (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    path TEXT UNIQUE NOT NULL,
    name TEXT NOT NULL,
    initialized_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_analyzed TIMESTAMP
);

-- Commits extracted from git log
CREATE TABLE IF NOT EXISTS commits (
    sha TEXT PRIMARY KEY,
    author_name TEXT NOT NULL,
    author_email TEXT NOT NULL,
    commit_date TIMESTAMP NOT NULL,
    message TEXT,
    repository_id INTEGER NOT NULL,
    FOREIGN KEY (repository_id) REFERENCES repositories(id) ON DELETE CASCADE
);

-- File changes per commit (granular change tracking)
CREATE TABLE IF NOT EXISTS file_changes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    commit_sha TEXT NOT NULL,
    file_path TEXT NOT NULL,
    lines_added INTEGER DEFAULT 0,
    lines_deleted INTEGER DEFAULT 0,
    change_type TEXT CHECK(change_type IN ('A', 'M', 'D', 'R', 'C')),
    old_path TEXT,  -- For renames
    FOREIGN KEY (commit_sha) REFERENCES commits(sha) ON DELETE CASCADE
);

-- Aggregated file metrics (computed for performance)
CREATE TABLE IF NOT EXISTS file_metrics (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    repository_id INTEGER NOT NULL,
    file_path TEXT NOT NULL,
    total_commits INTEGER DEFAULT 0,
    total_churn INTEGER DEFAULT 0,  -- sum(lines_added + lines_deleted)
    total_additions INTEGER DEFAULT 0,
    total_deletions INTEGER DEFAULT 0,
    unique_authors INTEGER DEFAULT 0,
    first_commit_date TIMESTAMP,
    last_commit_date TIMESTAMP,
    risk_score REAL DEFAULT 0.0,
    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (repository_id) REFERENCES repositories(id) ON DELETE CASCADE,
    UNIQUE(repository_id, file_path)
);

-- Performance indexes
CREATE INDEX IF NOT EXISTS idx_file_changes_file ON file_changes(file_path);
CREATE INDEX IF NOT EXISTS idx_file_changes_commit ON file_changes(commit_sha);
CREATE INDEX IF NOT EXISTS idx_commits_date ON commits(commit_date);
CREATE INDEX IF NOT EXISTS idx_commits_repo ON commits(repository_id);
CREATE INDEX IF NOT EXISTS idx_file_metrics_repo ON file_metrics(repository_id);
CREATE INDEX IF NOT EXISTS idx_file_metrics_risk ON file_metrics(risk_score DESC);
CREATE INDEX IF NOT EXISTS idx_file_metrics_churn ON file_metrics(total_churn DESC);

-- Metadata table for schema versioning
CREATE TABLE IF NOT EXISTS metadata (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL
);

INSERT OR IGNORE INTO metadata (key, value) VALUES ('schema_version', '1');
"""


def get_schema():
    """Returns the complete database schema as SQL string."""
    return SCHEMA_SQL


def get_schema_version():
    """Returns the current schema version."""
    return SCHEMA_VERSION
