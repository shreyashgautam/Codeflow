#!/usr/bin/env python3
"""
CodeFlow - CLI-Based Codebase Evolution Analyzer v2.0

Main entry point for the CLI application.
"""

import click
from .cli.commands import (
    init_command,
    hotspots_command,
    churn_command,
    risk_score_command,
    security_command,
    changes_command,
    precommit_command,
    filter_command
)


@click.group()
@click.version_option(version="2.4.0", prog_name="codeflow")
def cli():
    """
    CodeFlow v2.0 - Software Evolution Intelligence Tool
    
    Analyze Git repositories to understand code evolution patterns,
    identify hotspots, assess risk, detect secrets, and track technical debt.
    """
    pass


@cli.command(name="init")
@click.option(
    '--path',
    type=click.Path(exists=True),
    default=None,
    help='Path to Git repository (defaults to current directory)'
)
@click.option(
    '--max-commits',
    type=int,
    default=10000,
    help='Maximum number of commits to analyze (default: 10000)'
)
def init(path, max_commits):
    """
    Initialize CodeFlow for a Git repository.
    
    This command:
    - Validates the Git repository
    - Creates a local SQLite database
    - Extracts commit history and file changes
    - Computes initial metrics (churn, frequency, risk scores)
    
    Example:
        codeflow init
        codeflow init --path /path/to/repo
        codeflow init --max-commits 5000
    """
    init_command(repo_path=path, max_commits=max_commits)


@cli.command(name="hotspots")
@click.option(
    '--path',
    type=click.Path(exists=True),
    default=None,
    help='Path to Git repository (defaults to current directory)'
)
@click.option(
    '--limit',
    type=int,
    default=20,
    help='Number of top hotspots to display (default: 20)'
)
def hotspots(path, limit):
    """
    Identify and display hotspot files.
    
    Hotspots are files that have both:
    - High change frequency (modified often)
    - High code churn (many lines added/deleted)
    
    These files represent the most unstable and risky parts of your codebase.
    
    Example:
        codeflow hotspots
        codeflow hotspots --limit 50
    """
    hotspots_command(repo_path=path, limit=limit)


@cli.command(name="churn")
@click.option(
    '--path',
    type=click.Path(exists=True),
    default=None,
    help='Path to Git repository (defaults to current directory)'
)
@click.option(
    '--last',
    type=str,
    default='3m',
    help='Time window to analyze (e.g., 1w, 2w, 1m, 3m, 6m, 1y)'
)
def churn(path, last):
    """
    Analyze code churn over a time period.
    
    Code churn = lines added + lines deleted
    
    High churn indicates:
    - Active development
    - Potential instability
    - Possible technical debt accumulation
    
    Example:
        codeflow churn --last 3m
        codeflow churn --last 1y
        codeflow churn --last 2w
    """
    churn_command(repo_path=path, last=last)


@cli.command(name="risk-score")
@click.argument('directory')
@click.option(
    '--path',
    type=click.Path(exists=True),
    default=None,
    help='Path to Git repository (defaults to current directory)'
)
def risk_score(directory, path):
    """
    Calculate risk scores for files in a directory.
    
    Risk score is computed from:
    - Change frequency (how often modified)
    - Recency (recent changes are riskier)
    - Author diversity (coordination complexity)
    - Churn magnitude (instability indicator)
    
    Risk categories: CRITICAL, HIGH, MEDIUM, LOW, MINIMAL
    
    Example:
        codeflow risk-score src/
        codeflow risk-score app/models/
        codeflow risk-score .
    """
    risk_score_command(path=directory, repo_path=path)


if __name__ == '__main__':
    cli()


@cli.command(name="security")
@click.option(
    '--path',
    type=click.Path(exists=True),
    default=None,
    help='Path to Git repository (defaults to current directory)'
)
def security(path):
    """
    Scan repository for secrets and security issues.
    
    Detects:
    - API keys and tokens
    - Passwords and secrets
    - AWS credentials
    - Database connection strings
    - Private keys
    - JWT tokens
    
    Example:
        codeflow security
        codeflow security --path /path/to/repo
    """
    security_command(repo_path=path)


@cli.command(name="changes")
@click.argument('file_path')
@click.option(
    '--path',
    type=click.Path(exists=True),
    default=None,
    help='Path to Git repository (defaults to current directory)'
)
@click.option(
    '--limit',
    type=int,
    default=10,
    help='Number of recent changes to show (default: 10)'
)
def changes(file_path, path, limit):
    """
    View detailed change history for a specific file.
    
    Shows:
    - Recent commits that modified the file
    - Lines added/deleted per change
    - Author and date information
    - Change chunks with context
    
    Example:
        codeflow changes src/App.tsx
        codeflow changes backend/api.py --limit 20
    """
    changes_command(file_path=file_path, repo_path=path, limit=limit)


@cli.command(name="precommit")
@click.option(
    '--path',
    type=click.Path(exists=True),
    default=None,
    help='Path to Git repository (defaults to current directory)'
)
def precommit(path):
    """
    Pre-commit safety check - run before committing.
    
    Checks:
    - Secrets and API keys in code
    - High-risk files being committed
    - .env file usage compliance
    
    Use this before committing to catch issues early.
    
    Example:
        codeflow precommit
        git add . && codeflow precommit && git commit
    """
    precommit_command(repo_path=path)


@cli.command(name="filter")
@click.argument('path_filter')
@click.option(
    '--path',
    type=click.Path(exists=True),
    default=None,
    help='Path to Git repository (defaults to current directory)'
)
@click.option(
    '--limit',
    type=int,
    default=20,
    help='Number of results to show (default: 20)'
)
def filter_analysis(path_filter, path, limit):
    """
    Analyze only files matching a path filter.
    
    Useful for focusing on specific areas:
    - Frontend: src/components/
    - Backend: backend/ or api/
    - Specific file type: *.tsx
    
    Example:
        codeflow filter src/
        codeflow filter backend/
        codeflow filter src/components/
    """
    filter_command(path_filter=path_filter, repo_path=path, limit=limit)


if __name__ == '__main__':
    cli()
