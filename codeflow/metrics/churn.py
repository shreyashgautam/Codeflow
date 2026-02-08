"""
Code churn calculation engine.

Churn = lines added + lines deleted over time
High churn indicates instability and potential technical debt.
"""

from typing import Dict, List, Any
from datetime import datetime, timedelta


class ChurnCalculator:
    """Calculates code churn metrics."""
    
    @staticmethod
    def calculate_total_churn(file_changes: List[Dict[str, Any]]) -> int:
        """
        Calculate total churn from file changes.
        
        Churn = sum(lines_added + lines_deleted)
        
        Args:
            file_changes: List of file change records
        
        Returns:
            Total churn value
        """
        total = 0
        for change in file_changes:
            total += change.get('lines_added', 0) + change.get('lines_deleted', 0)
        return total
    
    @staticmethod
    def calculate_churn_by_file(file_changes: List[Dict[str, Any]]) -> Dict[str, int]:
        """
        Calculate churn per file.
        
        Args:
            file_changes: List of file change records
        
        Returns:
            Dictionary mapping file_path to churn value
        """
        churn_map = {}
        
        for change in file_changes:
            file_path = change['file_path']
            churn = change.get('lines_added', 0) + change.get('lines_deleted', 0)
            
            if file_path in churn_map:
                churn_map[file_path] += churn
            else:
                churn_map[file_path] = churn
        
        return churn_map
    
    @staticmethod
    def calculate_churn_trend(file_changes: List[Dict[str, Any]], 
                              window_days: int = 30) -> List[Dict[str, Any]]:
        """
        Calculate churn trend over time windows.
        
        Args:
            file_changes: List of file change records with commit_date
            window_days: Size of time window in days
        
        Returns:
            List of trend data points
        """
        if not file_changes:
            return []
        
        # Sort by date
        sorted_changes = sorted(
            file_changes, 
            key=lambda x: x.get('commit_date', '')
        )
        
        if not sorted_changes:
            return []
        
        # Get date range
        first_date = datetime.fromisoformat(sorted_changes[0]['commit_date'])
        last_date = datetime.fromisoformat(sorted_changes[-1]['commit_date'])
        
        # Create windows
        trend = []
        current_date = first_date
        
        while current_date <= last_date:
            window_end = current_date + timedelta(days=window_days)
            
            # Calculate churn in this window
            window_churn = 0
            window_commits = 0
            
            for change in sorted_changes:
                change_date = datetime.fromisoformat(change['commit_date'])
                if current_date <= change_date < window_end:
                    window_churn += change.get('lines_added', 0) + change.get('lines_deleted', 0)
                    window_commits += 1
            
            trend.append({
                'start_date': current_date.isoformat(),
                'end_date': window_end.isoformat(),
                'churn': window_churn,
                'commits': window_commits
            })
            
            current_date = window_end
        
        return trend
    
    @staticmethod
    def calculate_churn_rate(file_changes: List[Dict[str, Any]], 
                             time_period_days: int) -> float:
        """
        Calculate average churn rate (churn per day).
        
        Args:
            file_changes: List of file change records
            time_period_days: Time period in days
        
        Returns:
            Average churn per day
        """
        if time_period_days <= 0:
            return 0.0
        
        total_churn = ChurnCalculator.calculate_total_churn(file_changes)
        return total_churn / time_period_days
    
    @staticmethod
    def identify_high_churn_files(churn_by_file: Dict[str, int], 
                                   threshold_percentile: float = 0.9) -> List[str]:
        """
        Identify files with churn above a percentile threshold.
        
        Args:
            churn_by_file: Dictionary of file to churn values
            threshold_percentile: Percentile threshold (0.9 = top 10%)
        
        Returns:
            List of high-churn file paths
        """
        if not churn_by_file:
            return []
        
        sorted_files = sorted(
            churn_by_file.items(), 
            key=lambda x: x[1], 
            reverse=True
        )
        
        threshold_index = int(len(sorted_files) * (1 - threshold_percentile))
        threshold_index = max(0, threshold_index)
        
        high_churn_files = [f[0] for f in sorted_files[:threshold_index + 1]]
        return high_churn_files
    
    @staticmethod
    def calculate_net_change(file_changes: List[Dict[str, Any]]) -> Dict[str, int]:
        """
        Calculate net line change (additions - deletions).
        
        Useful for understanding if churn is due to growth or refactoring.
        
        Args:
            file_changes: List of file change records
        
        Returns:
            Dictionary with net_additions, net_deletions, net_change
        """
        total_additions = sum(c.get('lines_added', 0) for c in file_changes)
        total_deletions = sum(c.get('lines_deleted', 0) for c in file_changes)
        
        return {
            'total_additions': total_additions,
            'total_deletions': total_deletions,
            'net_change': total_additions - total_deletions,
            'churn': total_additions + total_deletions
        }
