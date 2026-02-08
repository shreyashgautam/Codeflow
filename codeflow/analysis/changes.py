"""
Change analyzer for viewing detailed file changes.
Shows chunks, diffs, and evolution patterns.
"""

from typing import List, Dict, Any
from ..git_parser.repository import GitRepository


class ChangeAnalyzer:
    """Analyzes detailed changes in files."""
    
    def __init__(self, repo: GitRepository):
        self.repo = repo
    
    def get_file_changes(self, file_path: str, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Get detailed changes for a specific file.
        
        Args:
            file_path: Path to file
            limit: Number of recent commits to show
        
        Returns:
            List of change records with diffs
        """
        # Get commit history for file
        log_output = self.repo.get_file_history(file_path)
        
        if not log_output:
            return []
        
        changes = []
        lines = log_output.strip().split('\n')[:limit]
        
        for line in lines:
            if not line:
                continue
            
            parts = line.split('\x1F')
            if len(parts) >= 5:
                commit_sha = parts[0]
                
                # Get diff for this commit
                diff = self._get_commit_diff(commit_sha, file_path)
                
                changes.append({
                    'sha': commit_sha[:8],
                    'author': parts[1],
                    'date': parts[3],
                    'message': parts[4],
                    'diff': diff
                })
        
        return changes
    
    def _get_commit_diff(self, commit_sha: str, file_path: str) -> Dict[str, Any]:
        """Get diff statistics for a specific commit and file."""
        try:
            result = self.repo._run_git_command([
                'show', '--numstat', '--format=', commit_sha, '--', file_path
            ])
            
            if result.stdout:
                parts = result.stdout.strip().split('\t')
                if len(parts) >= 2:
                    added = int(parts[0]) if parts[0] != '-' else 0
                    deleted = int(parts[1]) if parts[1] != '-' else 0
                    
                    return {
                        'additions': added,
                        'deletions': deleted,
                        'total': added + deleted
                    }
        except:
            pass
        
        return {'additions': 0, 'deletions': 0, 'total': 0}
    
    def get_chunk_changes(self, file_path: str, 
                          commit_sha: str = None) -> List[Dict[str, Any]]:
        """
        Get detailed chunk-by-chunk changes.
        
        Args:
            file_path: Path to file
            commit_sha: Specific commit (default: latest)
        
        Returns:
            List of change chunks with line numbers
        """
        if not commit_sha:
            # Get latest commit for file
            log_output = self.repo.get_file_history(file_path)
            if log_output:
                commit_sha = log_output.split('\x1F')[0].split('\n')[0]
        
        if not commit_sha:
            return []
        
        try:
            # Get unified diff
            result = self.repo._run_git_command([
                'show', commit_sha, '--', file_path
            ])
            
            return self._parse_unified_diff(result.stdout)
        except:
            return []
    
    def _parse_unified_diff(self, diff_output: str) -> List[Dict[str, Any]]:
        """Parse unified diff format into chunks."""
        chunks = []
        current_chunk = None
        
        lines = diff_output.split('\n')
        
        for line in lines:
            if line.startswith('@@'):
                # New chunk header
                if current_chunk:
                    chunks.append(current_chunk)
                
                # Parse chunk header: @@ -old_start,old_count +new_start,new_count @@
                parts = line.split('@@')[1].strip().split()
                
                current_chunk = {
                    'header': line,
                    'additions': [],
                    'deletions': [],
                    'context': []
                }
            
            elif current_chunk:
                if line.startswith('+') and not line.startswith('+++'):
                    current_chunk['additions'].append(line[1:])
                elif line.startswith('-') and not line.startswith('---'):
                    current_chunk['deletions'].append(line[1:])
                elif line.startswith(' '):
                    current_chunk['context'].append(line[1:])
        
        if current_chunk:
            chunks.append(current_chunk)
        
        return chunks
    
    def get_top_changed_files(self, since: str = None, 
                               limit: int = 20) -> List[Dict[str, Any]]:
        """
        Get files with most changes.
        
        Args:
            since: Date to start from (git format)
            limit: Number of files to return
        
        Returns:
            List of files with change counts
        """
        args = ['log', '--numstat', '--format=', '--all']
        
        if since:
            args.append(f'--since={since}')
        
        result = self.repo._run_git_command(args)
        
        file_stats = {}
        
        for line in result.stdout.split('\n'):
            if not line or not '\t' in line:
                continue
            
            parts = line.split('\t')
            if len(parts) >= 3:
                added = int(parts[0]) if parts[0] != '-' else 0
                deleted = int(parts[1]) if parts[1] != '-' else 0
                file_path = parts[2]
                
                if file_path not in file_stats:
                    file_stats[file_path] = {
                        'path': file_path,
                        'changes': 0,
                        'additions': 0,
                        'deletions': 0
                    }
                
                file_stats[file_path]['changes'] += 1
                file_stats[file_path]['additions'] += added
                file_stats[file_path]['deletions'] += deleted
        
        # Sort by total changes
        sorted_files = sorted(
            file_stats.values(),
            key=lambda x: x['changes'],
            reverse=True
        )
        
        return sorted_files[:limit]
