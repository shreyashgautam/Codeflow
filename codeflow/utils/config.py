"""
Configuration management for CodeFlow.
"""

import os
from pathlib import Path


def get_config():
    """Get application configuration."""
    return {
        'db_dir': '.codeflow',
        'db_name': 'codeflow.db',
        'default_limit': 20,
        'max_commits_to_process': 10000,  # Safety limit
    }


def get_db_path(repo_path: str = None) -> str:
    """
    Get database path for a repository.
    
    Args:
        repo_path: Repository path. If None, uses current directory.
    
    Returns:
        Full path to database file
    """
    if repo_path is None:
        repo_path = os.getcwd()
    
    config = get_config()
    db_dir = os.path.join(repo_path, config['db_dir'])
    return os.path.join(db_dir, config['db_name'])


def get_codeflow_dir(repo_path: str = None) -> str:
    """Get the .codeflow directory path."""
    if repo_path is None:
        repo_path = os.getcwd()
    
    config = get_config()
    return os.path.join(repo_path, config['db_dir'])
