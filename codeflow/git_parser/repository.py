"""
Git repository operations wrapper.
Executes git commands and validates repository state.
"""

import os
import subprocess
from pathlib import Path
from typing import Optional, List


class GitRepository:
    """Wrapper for Git repository operations."""
    
    def __init__(self, repo_path: str = None):
        """
        Initialize Git repository wrapper.
        
        Args:
            repo_path: Path to git repository. Defaults to current directory.
        """
        self.repo_path = repo_path or os.getcwd()
        self.repo_path = os.path.abspath(self.repo_path)
        
        if not self.is_git_repository():
            raise ValueError(f"Not a git repository: {self.repo_path}")
    
    def is_git_repository(self) -> bool:
        """Check if the path is a valid git repository."""
        git_dir = os.path.join(self.repo_path, '.git')
        return os.path.isdir(git_dir)
    
    def _run_git_command(self, args: List[str], capture_output: bool = True) -> subprocess.CompletedProcess:
        """
        Execute a git command.
        
        Args:
            args: Git command arguments (without 'git' prefix)
            capture_output: Whether to capture stdout/stderr
        
        Returns:
            CompletedProcess instance
        """
        cmd = ['git'] + args
        
        try:
            result = subprocess.run(
                cmd,
                cwd=self.repo_path,
                capture_output=capture_output,
                text=True,
                check=True
            )
            return result
        except subprocess.CalledProcessError as e:
            raise RuntimeError(f"Git command failed: {' '.join(cmd)}\n{e.stderr}")
    
    def get_repository_name(self) -> str:
        """Get the repository name from the path."""
        return os.path.basename(self.repo_path)
    
    def get_commit_log(self, max_count: Optional[int] = None, 
                       since: Optional[str] = None,
                       until: Optional[str] = None) -> str:
        """
        Get git commit log with detailed information.
        
        Args:
            max_count: Maximum number of commits to retrieve
            since: Only commits after this date (git date format)
            until: Only commits before this date (git date format)
        
        Returns:
            Git log output as string
        """
        # Custom format: SHA|Author Name|Author Email|Date|Subject
        # Using ASCII field separator (0x1F) for reliable parsing
        format_str = "%H%x1F%an%x1F%ae%x1F%ai%x1F%s"
        
        args = ['log', f'--pretty=format:{format_str}', '--all']
        
        if max_count:
            args.append(f'--max-count={max_count}')
        
        if since:
            args.append(f'--since={since}')
        
        if until:
            args.append(f'--until={until}')
        
        result = self._run_git_command(args)
        return result.stdout
    
    def get_commit_stats(self, commit_sha: str) -> str:
        """
        Get file change statistics for a specific commit.
        
        Args:
            commit_sha: Commit SHA hash
        
        Returns:
            Git diff stat output
        """
        # Get numstat for accurate line counts
        args = ['show', '--numstat', '--format=', commit_sha]
        result = self._run_git_command(args)
        return result.stdout
    
    def get_file_diff(self, commit_sha: str) -> str:
        """
        Get detailed diff for a commit.
        
        Args:
            commit_sha: Commit SHA hash
        
        Returns:
            Git diff output
        """
        args = ['show', '--name-status', '--format=', commit_sha]
        result = self._run_git_command(args)
        return result.stdout
    
    def get_all_commits_with_stats(self, max_count: Optional[int] = None,
                                     since: Optional[str] = None) -> str:
        """
        Get all commits with file statistics in one call.
        More efficient than individual commit queries.
        
        Returns:
            Combined log output with stats
        """
        format_str = "COMMIT_START%x1F%H%x1F%an%x1F%ae%x1F%ai%x1F%s%x1FCOMMIT_END"
        
        args = ['log', f'--pretty=format:{format_str}', '--numstat', '--all']
        
        if max_count:
            args.append(f'--max-count={max_count}')
        
        if since:
            args.append(f'--since={since}')
        
        result = self._run_git_command(args)
        return result.stdout
    
    def get_file_history(self, file_path: str) -> str:
        """
        Get commit history for a specific file.
        
        Args:
            file_path: Relative path to file
        
        Returns:
            Git log output for file
        """
        format_str = "%H%x1F%an%x1F%ae%x1F%ai%x1F%s"
        args = ['log', f'--pretty=format:{format_str}', '--follow', '--', file_path]
        
        try:
            result = self._run_git_command(args)
            return result.stdout
        except RuntimeError:
            # File might not exist or have no history
            return ""
    
    def get_total_commit_count(self) -> int:
        """Get total number of commits in repository."""
        try:
            result = self._run_git_command(['rev-list', '--count', '--all'])
            return int(result.stdout.strip())
        except:
            return 0
    
    def get_branch_name(self) -> str:
        """Get current branch name."""
        try:
            result = self._run_git_command(['rev-parse', '--abbrev-ref', 'HEAD'])
            return result.stdout.strip()
        except:
            return "unknown"
    
    def file_exists_in_history(self, file_path: str) -> bool:
        """Check if file exists in git history."""
        try:
            self._run_git_command(['log', '-1', '--', file_path])
            return True
        except:
            return False
