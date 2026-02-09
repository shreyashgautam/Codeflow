"""
Database management for codebase evolution analysis.
Handles all SQLite operations with connection pooling and error handling.
"""

import sqlite3
import os
from pathlib import Path
from datetime import datetime
from typing import Optional, List, Dict, Any
from contextlib import contextmanager

from .schema import get_schema


class Database:
    """SQLite database manager for CodeFlow."""
    
    def __init__(self, db_path: Optional[str] = None):
        """
        Initialize database connection.
        
        Args:
            db_path: Path to SQLite database file. If None, uses default location.
        """
        if db_path is None:
            # Default: .codeflow/codeflow.db in current directory
            db_path = os.path.join(os.getcwd(), '.codeflow', 'codeflow.db')
        
        self.db_path = db_path
        self._ensure_directory()
        self.connection = None
    
    def _ensure_directory(self):
        """Ensure the database directory exists."""
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
    
    def connect(self):
        """Establish database connection."""
        if self.connection is None:
            self.connection = sqlite3.connect(self.db_path)
            self.connection.row_factory = sqlite3.Row  # Enable column access by name
            # Enable foreign key constraints
            self.connection.execute("PRAGMA foreign_keys = ON")
        return self.connection
    
    def close(self):
        """Close database connection."""
        if self.connection:
            self.connection.close()
            self.connection = None
    
    @contextmanager
    def transaction(self):
        """Context manager for database transactions."""
        conn = self.connect()
        try:
            yield conn
            conn.commit()
        except Exception as e:
            conn.rollback()
            raise e
    
    def initialize_schema(self):
        """Create database schema if it doesn't exist."""
        with self.transaction() as conn:
            conn.executescript(get_schema())
    
    def insert_repository(self, path: str, name: str) -> int:
        """
        Insert or update repository record.
        
        Returns:
            Repository ID
        """
        with self.transaction() as conn:
            cursor = conn.execute(
                """
                INSERT INTO repositories (path, name, initialized_at)
                VALUES (?, ?, ?)
                ON CONFLICT(path) DO UPDATE SET
                    name = excluded.name,
                    last_analyzed = CURRENT_TIMESTAMP
                RETURNING id
                """,
                (path, name, datetime.now())
            )
            return cursor.fetchone()[0]
    
    def get_repository(self, path: str) -> Optional[Dict[str, Any]]:
        """Get repository by path."""
        conn = self.connect()
        cursor = conn.execute(
            "SELECT * FROM repositories WHERE path = ?",
            (path,)
        )
        row = cursor.fetchone()
        return dict(row) if row else None
    
    def insert_commit(self, commit_data: Dict[str, Any], repository_id: int):
        """Insert a commit record."""
        with self.transaction() as conn:
            conn.execute(
                """
                INSERT OR IGNORE INTO commits 
                (sha, author_name, author_email, commit_date, message, repository_id)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    commit_data['sha'],
                    commit_data['author_name'],
                    commit_data['author_email'],
                    commit_data['commit_date'],
                    commit_data['message'],
                    repository_id
                )
            )
    
    def insert_file_change(self, change_data: Dict[str, Any]):
        """Insert a file change record."""
        with self.transaction() as conn:
            conn.execute(
                """
                INSERT INTO file_changes 
                (commit_sha, file_path, lines_added, lines_deleted, change_type, old_path)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    change_data['commit_sha'],
                    change_data['file_path'],
                    change_data['lines_added'],
                    change_data['lines_deleted'],
                    change_data['change_type'],
                    change_data.get('old_path')
                )
            )
    
    def bulk_insert_commits(self, commits: List[Dict[str, Any]], repository_id: int):
        """Bulk insert commits for performance."""
        with self.transaction() as conn:
            conn.executemany(
                """
                INSERT OR IGNORE INTO commits 
                (sha, author_name, author_email, commit_date, message, repository_id)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                [
                    (
                        c['sha'],
                        c['author_name'],
                        c['author_email'],
                        c['commit_date'],
                        c['message'],
                        repository_id
                    )
                    for c in commits
                ]
            )
    
    def bulk_insert_file_changes(self, changes: List[Dict[str, Any]]):
        """Bulk insert file changes for performance."""
        with self.transaction() as conn:
            conn.executemany(
                """
                INSERT INTO file_changes 
                (commit_sha, file_path, lines_added, lines_deleted, change_type, old_path)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                [
                    (
                        c['commit_sha'],
                        c['file_path'],
                        c['lines_added'],
                        c['lines_deleted'],
                        c['change_type'],
                        c.get('old_path')
                    )
                    for c in changes
                ]
            )
    
    def compute_file_metrics(self, repository_id: int):
        """
        Compute and store aggregated file metrics.
        This is the core analytics computation.
        """
        with self.transaction() as conn:
            # First, clear existing metrics
            conn.execute(
                "DELETE FROM file_metrics WHERE repository_id = ?",
                (repository_id,)
            )
            
            # Compute metrics from file_changes and commits
            conn.execute(
                """
                INSERT INTO file_metrics 
                (repository_id, file_path, total_commits, total_churn, 
                 total_additions, total_deletions, unique_authors, 
                 first_commit_date, last_commit_date)
                SELECT 
                    ? as repository_id,
                    fc.file_path,
                    COUNT(DISTINCT fc.commit_sha) as total_commits,
                    SUM(fc.lines_added + fc.lines_deleted) as total_churn,
                    SUM(fc.lines_added) as total_additions,
                    SUM(fc.lines_deleted) as total_deletions,
                    COUNT(DISTINCT c.author_email) as unique_authors,
                    MIN(c.commit_date) as first_commit_date,
                    MAX(c.commit_date) as last_commit_date
                FROM file_changes fc
                JOIN commits c ON fc.commit_sha = c.sha
                WHERE c.repository_id = ?
                GROUP BY fc.file_path
                """,
                (repository_id, repository_id)
            )
    
    def get_file_metrics(self, repository_id: int, 
                         order_by: str = 'total_churn', 
                         limit: Optional[int] = None) -> List[Dict[str, Any]]:
        """
        Retrieve file metrics with optional ordering and limit.
        
        Args:
            repository_id: Repository ID
            order_by: Column to order by (total_churn, risk_score, total_commits)
            limit: Maximum number of results
        """
        conn = self.connect()
        
        # Validate order_by to prevent SQL injection
        valid_orders = ['total_churn', 'risk_score', 'total_commits', 'unique_authors']
        if order_by not in valid_orders:
            order_by = 'total_churn'
        
        query = f"""
            SELECT * FROM file_metrics 
            WHERE repository_id = ?
            ORDER BY {order_by} DESC
        """
        
        if limit:
            query += f" LIMIT {int(limit)}"
        
        cursor = conn.execute(query, (repository_id,))
        return [dict(row) for row in cursor.fetchall()]
    
    def get_file_changes_in_period(self, repository_id: int, 
                                     start_date: datetime, 
                                     end_date: datetime) -> List[Dict[str, Any]]:
        """Get file changes within a time period."""
        conn = self.connect()
        cursor = conn.execute(
            """
            SELECT fc.*, c.commit_date, c.author_name
            FROM file_changes fc
            JOIN commits c ON fc.commit_sha = c.sha
            WHERE c.repository_id = ?
                AND c.commit_date BETWEEN ? AND ?
            ORDER BY c.commit_date DESC
            """,
            (repository_id, start_date, end_date)
        )
        return [dict(row) for row in cursor.fetchall()]
    
    def get_churn_by_file(self, repository_id: int, 
                          start_date: Optional[datetime] = None,
                          end_date: Optional[datetime] = None) -> List[Dict[str, Any]]:
        """Calculate churn per file, optionally within a date range."""
        conn = self.connect()
        
        if start_date and end_date:
            cursor = conn.execute(
                """
                SELECT 
                    fc.file_path,
                    SUM(fc.lines_added + fc.lines_deleted) as churn,
                    SUM(fc.lines_added) as additions,
                    SUM(fc.lines_deleted) as deletions,
                    COUNT(DISTINCT fc.commit_sha) as commit_count
                FROM file_changes fc
                JOIN commits c ON fc.commit_sha = c.sha
                WHERE c.repository_id = ?
                    AND c.commit_date BETWEEN ? AND ?
                GROUP BY fc.file_path
                ORDER BY churn DESC
                """,
                (repository_id, start_date, end_date)
            )
        else:
            cursor = conn.execute(
                """
                SELECT 
                    fc.file_path,
                    SUM(fc.lines_added + fc.lines_deleted) as churn,
                    SUM(fc.lines_added) as additions,
                    SUM(fc.lines_deleted) as deletions,
                    COUNT(DISTINCT fc.commit_sha) as commit_count
                FROM file_changes fc
                JOIN commits c ON fc.commit_sha = c.sha
                WHERE c.repository_id = ?
                GROUP BY fc.file_path
                ORDER BY churn DESC
                """,
                (repository_id,)
            )
        
        return [dict(row) for row in cursor.fetchall()]
    
    def update_risk_scores(self, repository_id: int, risk_scores: Dict[str, float]):
        """Update risk scores for files."""
        with self.transaction() as conn:
            conn.executemany(
                """
                UPDATE file_metrics 
                SET risk_score = ?, last_updated = CURRENT_TIMESTAMP
                WHERE repository_id = ? AND file_path = ?
                """,
                [(score, repository_id, path) for path, score in risk_scores.items()]
            )
    
    def get_files_by_path_prefix(self, repository_id: int, 
                                   path_prefix: str) -> List[Dict[str, Any]]:
        """Get all files matching a path prefix."""
        conn = self.connect()
        cursor = conn.execute(
            """
            SELECT * FROM file_metrics
            WHERE repository_id = ? AND file_path LIKE ?
            ORDER BY risk_score DESC
            """,
            (repository_id, f"{path_prefix}%")
        )
        return [dict(row) for row in cursor.fetchall()]
    
    def get_commit_count(self, repository_id: int) -> int:
        """Get total number of commits."""
        conn = self.connect()
        cursor = conn.execute(
            "SELECT COUNT(*) FROM commits WHERE repository_id = ?",
            (repository_id,)
        )
        return cursor.fetchone()[0]
