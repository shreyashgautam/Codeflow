"""
Git log parsing logic.
Extracts structured data from git command outputs.
"""

from datetime import datetime
from typing import List, Dict, Any, Optional
import re


class GitLogParser:
    """Parser for git log and diff output."""
    
    FIELD_SEPARATOR = '\x1F'  # ASCII Unit Separator
    
    @staticmethod
    def parse_commit_log(log_output: str) -> List[Dict[str, Any]]:
        """
        Parse git log output into structured commit data.
        
        Expected format: SHA|Author Name|Author Email|Date|Subject
        
        Args:
            log_output: Raw git log output
        
        Returns:
            List of commit dictionaries
        """
        commits = []
        
        if not log_output.strip():
            return commits
        
        for line in log_output.strip().split('\n'):
            if not line:
                continue
            
            parts = line.split(GitLogParser.FIELD_SEPARATOR)
            
            if len(parts) >= 5:
                commits.append({
                    'sha': parts[0],
                    'author_name': parts[1],
                    'author_email': parts[2],
                    'commit_date': GitLogParser._parse_git_date(parts[3]),
                    'message': parts[4]
                })
        
        return commits
    
    @staticmethod
    def parse_numstat(numstat_output: str) -> List[Dict[str, Any]]:
        """
        Parse git numstat output (from git show --numstat).
        
        Format: <added>\t<deleted>\t<filename>
        
        Args:
            numstat_output: Raw numstat output
        
        Returns:
            List of file change dictionaries
        """
        changes = []
        
        for line in numstat_output.strip().split('\n'):
            if not line:
                continue
            
            parts = line.split('\t')
            
            if len(parts) >= 3:
                added = parts[0]
                deleted = parts[1]
                file_path = parts[2]
                
                # Handle binary files (shown as '-')
                try:
                    lines_added = int(added) if added != '-' else 0
                    lines_deleted = int(deleted) if deleted != '-' else 0
                except ValueError:
                    lines_added = 0
                    lines_deleted = 0
                
                changes.append({
                    'file_path': file_path,
                    'lines_added': lines_added,
                    'lines_deleted': lines_deleted,
                    'change_type': 'M'  # Modified (default)
                })
        
        return changes
    
    @staticmethod
    def parse_name_status(name_status_output: str) -> List[Dict[str, Any]]:
        """
        Parse git name-status output.
        
        Format: <status>\t<filename>
        Status: A (added), M (modified), D (deleted), R (renamed), C (copied)
        
        Args:
            name_status_output: Raw name-status output
        
        Returns:
            List of file change dictionaries with change_type
        """
        changes = []
        
        for line in name_status_output.strip().split('\n'):
            if not line:
                continue
            
            parts = line.split('\t')
            
            if len(parts) >= 2:
                status = parts[0][0]  # First character is the status
                file_path = parts[1] if len(parts) == 2 else parts[-1]
                old_path = parts[1] if len(parts) > 2 else None
                
                changes.append({
                    'file_path': file_path,
                    'change_type': status,
                    'old_path': old_path
                })
        
        return changes
    
    @staticmethod
    def parse_combined_log_with_stats(log_output: str) -> List[Dict[str, Any]]:
        """
        Parse combined git log output with numstat.
        
        This handles output from: git log --pretty=format:... --numstat
        
        Returns:
            List of commits with embedded file changes
        """
        commits = []
        current_commit = None
        
        lines = log_output.split('\n')
        
        for line in lines:
            if not line.strip():
                continue
            
            # Check if this is a commit header line
            if 'COMMIT_START' in line:
                # Save previous commit if exists
                if current_commit:
                    commits.append(current_commit)
                
                # Parse new commit
                line = line.replace('COMMIT_START' + GitLogParser.FIELD_SEPARATOR, '')
                line = line.replace(GitLogParser.FIELD_SEPARATOR + 'COMMIT_END', '')
                
                parts = line.split(GitLogParser.FIELD_SEPARATOR)
                
                if len(parts) >= 5:
                    current_commit = {
                        'sha': parts[0],
                        'author_name': parts[1],
                        'author_email': parts[2],
                        'commit_date': GitLogParser._parse_git_date(parts[3]),
                        'message': parts[4],
                        'file_changes': []
                    }
            
            # Parse numstat lines (file changes)
            elif current_commit and '\t' in line:
                parts = line.split('\t')
                
                if len(parts) >= 3:
                    added = parts[0]
                    deleted = parts[1]
                    file_path = parts[2]
                    
                    try:
                        lines_added = int(added) if added != '-' else 0
                        lines_deleted = int(deleted) if deleted != '-' else 0
                    except ValueError:
                        lines_added = 0
                        lines_deleted = 0
                    
                    # Determine change type from file path patterns
                    change_type = 'M'
                    old_path = None
                    
                    # Handle renames (format: old_path => new_path)
                    if '=>' in file_path:
                        rename_parts = file_path.split('=>')
                        if len(rename_parts) == 2:
                            old_path = rename_parts[0].strip().strip('{').strip('}')
                            file_path = rename_parts[1].strip().strip('{').strip('}')
                            change_type = 'R'
                    
                    current_commit['file_changes'].append({
                        'file_path': file_path,
                        'lines_added': lines_added,
                        'lines_deleted': lines_deleted,
                        'change_type': change_type,
                        'old_path': old_path
                    })
        
        # Don't forget the last commit
        if current_commit:
            commits.append(current_commit)
        
        return commits
    
    @staticmethod
    def _parse_git_date(date_str: str) -> str:
        """
        Parse git date string to ISO format.
        
        Args:
            date_str: Git date string (e.g., "2024-01-15 10:30:45 +0000")
        
        Returns:
            ISO format date string
        """
        try:
            # Git uses format: YYYY-MM-DD HH:MM:SS +ZZZZ
            dt = datetime.strptime(date_str[:19], '%Y-%m-%d %H:%M:%S')
            return dt.isoformat()
        except:
            return date_str
    
    @staticmethod
    def filter_code_files(file_changes: List[Dict[str, Any]], 
                          exclude_patterns: Optional[List[str]] = None) -> List[Dict[str, Any]]:
        """
        Filter file changes to only include code files.
        
        Args:
            file_changes: List of file change dictionaries
            exclude_patterns: Patterns to exclude (e.g., ['*.md', 'LICENSE'])
        
        Returns:
            Filtered list of file changes
        """
        if exclude_patterns is None:
            exclude_patterns = [
                '*.md', '*.txt', '*.log', '*.json', '*.xml', '*.yml', '*.yaml',
                'LICENSE', 'README', '.gitignore', '*.lock', 
                'package-lock.json', 'yarn.lock', 'composer.lock', 'Gemfile.lock',
                'poetry.lock', 'Pipfile.lock', '.codeflow.db', '*.min.js', '*.min.css',
                'dist/', 'build/', 'node_modules/', '.git/', '__pycache__/'
            ]
        
        filtered = []
        
        for change in file_changes:
            file_path = change['file_path']
            
            # Check if file matches any exclude pattern
            excluded = False
            for pattern in exclude_patterns:
                if pattern.startswith('*.'):
                    # Extension pattern
                    ext = pattern[1:]
                    if file_path.endswith(ext):
                        excluded = True
                        break
                elif pattern.endswith('/'):
                    # Directory pattern
                    if pattern[:-1] in file_path:
                        excluded = True
                        break
                else:
                    # Exact match or contains
                    if pattern in file_path:
                        excluded = True
                        break
            
            if not excluded:
                filtered.append(change)
        
        return filtered
