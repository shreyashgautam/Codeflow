"""
Change frequency analysis.

Tracks how often files are modified, which indicates:
- Active development areas
- Unstable modules
- Integration points
"""

from typing import Dict, List, Any
from collections import defaultdict


class FrequencyAnalyzer:
    """Analyzes file change frequency."""
    
    @staticmethod
    def calculate_change_frequency(file_changes: List[Dict[str, Any]]) -> Dict[str, int]:
        """
        Calculate how many times each file was changed.
        
        Args:
            file_changes: List of file change records (with commit_sha)
        
        Returns:
            Dictionary mapping file_path to number of commits
        """
        frequency = defaultdict(set)
        
        for change in file_changes:
            file_path = change['file_path']
            commit_sha = change.get('commit_sha', '')
            
            if commit_sha:
                frequency[file_path].add(commit_sha)
        
        # Convert sets to counts
        return {path: len(commits) for path, commits in frequency.items()}
    
    @staticmethod
    def calculate_author_diversity(file_changes: List[Dict[str, Any]]) -> Dict[str, int]:
        """
        Calculate number of unique authors per file.
        
        High author diversity can indicate:
        - Core infrastructure files
        - Integration points
        - Potential coordination issues
        
        Args:
            file_changes: List of file change records (with author_name)
        
        Returns:
            Dictionary mapping file_path to number of unique authors
        """
        authors = defaultdict(set)
        
        for change in file_changes:
            file_path = change['file_path']
            author = change.get('author_name', '')
            
            if author:
                authors[file_path].add(author)
        
        return {path: len(auth_set) for path, auth_set in authors.items()}
    
    @staticmethod
    def identify_hotspots(frequency: Dict[str, int], 
                          churn: Dict[str, int],
                          weight_frequency: float = 0.5,
                          weight_churn: float = 0.5) -> Dict[str, float]:
        """
        Identify hotspot files using combined frequency and churn.
        
        Hotspots are files that change frequently AND have high churn.
        These are the most risky and unstable parts of the codebase.
        
        Args:
            frequency: File change frequency map
            churn: File churn map
            weight_frequency: Weight for frequency (0-1)
            weight_churn: Weight for churn (0-1)
        
        Returns:
            Dictionary mapping file_path to hotspot score
        """
        # Normalize weights
        total_weight = weight_frequency + weight_churn
        weight_frequency /= total_weight
        weight_churn /= total_weight
        
        # Get all files
        all_files = set(frequency.keys()) | set(churn.keys())
        
        if not all_files:
            return {}
        
        # Normalize frequency and churn to 0-1 range
        max_frequency = max(frequency.values()) if frequency else 1
        max_churn = max(churn.values()) if churn else 1
        
        hotspots = {}
        
        for file_path in all_files:
            freq = frequency.get(file_path, 0)
            ch = churn.get(file_path, 0)
            
            normalized_freq = freq / max_frequency
            normalized_churn = ch / max_churn
            
            hotspot_score = (
                weight_frequency * normalized_freq +
                weight_churn * normalized_churn
            )
            
            hotspots[file_path] = hotspot_score
        
        return hotspots
    
    @staticmethod
    def calculate_modification_density(file_changes: List[Dict[str, Any]], 
                                        total_days: int) -> Dict[str, float]:
        """
        Calculate modification density (changes per day).
        
        Args:
            file_changes: List of file change records with dates
            total_days: Total time period in days
        
        Returns:
            Dictionary mapping file_path to modifications per day
        """
        if total_days <= 0:
            return {}
        
        frequency = FrequencyAnalyzer.calculate_change_frequency(file_changes)
        
        return {
            path: count / total_days 
            for path, count in frequency.items()
        }
    
    @staticmethod
    def get_top_n_files(metric_map: Dict[str, float], n: int = 10) -> List[tuple]:
        """
        Get top N files by metric value.
        
        Args:
            metric_map: Dictionary of file to metric value
            n: Number of top files to return
        
        Returns:
            List of (file_path, value) tuples, sorted descending
        """
        sorted_files = sorted(
            metric_map.items(),
            key=lambda x: x[1],
            reverse=True
        )
        
        return sorted_files[:n]
