"""
Temporal trend analysis for codebase evolution.

Analyzes how metrics change over time to identify:
- Growing technical debt
- Increasing instability
- Development velocity changes
"""

from typing import Dict, List, Any
from datetime import datetime, timedelta
from collections import defaultdict


class TrendAnalyzer:
    """Analyzes temporal trends in codebase evolution."""
    
    @staticmethod
    def analyze_churn_trend(file_changes: List[Dict[str, Any]], 
                            window_days: int = 30) -> List[Dict[str, Any]]:
        """
        Analyze churn trend over time windows.
        
        Args:
            file_changes: List of file changes with dates
            window_days: Size of time window in days
        
        Returns:
            List of time window statistics
        """
        if not file_changes:
            return []
        
        # Sort by date
        sorted_changes = sorted(
            file_changes,
            key=lambda x: x.get('commit_date', '')
        )
        
        # Group by time windows
        windows = defaultdict(lambda: {
            'churn': 0,
            'additions': 0,
            'deletions': 0,
            'commits': set(),
            'files': set()
        })
        
        for change in sorted_changes:
            try:
                date = datetime.fromisoformat(change['commit_date'])
                
                # Calculate window key (start of window)
                window_start = date - timedelta(days=date.day % window_days)
                window_key = window_start.strftime('%Y-%m-%d')
                
                # Accumulate stats
                windows[window_key]['churn'] += (
                    change.get('lines_added', 0) + 
                    change.get('lines_deleted', 0)
                )
                windows[window_key]['additions'] += change.get('lines_added', 0)
                windows[window_key]['deletions'] += change.get('lines_deleted', 0)
                windows[window_key]['commits'].add(change.get('commit_sha', ''))
                windows[window_key]['files'].add(change.get('file_path', ''))
            except:
                continue
        
        # Convert to list
        trend_data = []
        for window_key in sorted(windows.keys()):
            stats = windows[window_key]
            trend_data.append({
                'period': window_key,
                'churn': stats['churn'],
                'additions': stats['additions'],
                'deletions': stats['deletions'],
                'commits': len(stats['commits']),
                'files_changed': len(stats['files'])
            })
        
        return trend_data
    
    @staticmethod
    def calculate_trend_direction(trend_data: List[Dict[str, Any]], 
                                   metric_key: str = 'churn') -> str:
        """
        Calculate overall trend direction (increasing/decreasing/stable).
        
        Args:
            trend_data: List of trend data points
            metric_key: Metric to analyze
        
        Returns:
            Trend direction string
        """
        if len(trend_data) < 2:
            return "insufficient_data"
        
        # Simple linear trend analysis
        values = [d.get(metric_key, 0) for d in trend_data]
        
        # Calculate average of first half vs second half
        mid = len(values) // 2
        first_half_avg = sum(values[:mid]) / mid if mid > 0 else 0
        second_half_avg = sum(values[mid:]) / (len(values) - mid) if len(values) > mid else 0
        
        if second_half_avg > first_half_avg * 1.2:
            return "increasing"
        elif second_half_avg < first_half_avg * 0.8:
            return "decreasing"
        else:
            return "stable"
    
    @staticmethod
    def identify_velocity_changes(trend_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Identify periods with significant velocity changes.
        
        Args:
            trend_data: List of trend data points
        
        Returns:
            List of velocity change events
        """
        if len(trend_data) < 3:
            return []
        
        changes = []
        
        for i in range(1, len(trend_data) - 1):
            prev = trend_data[i - 1]
            curr = trend_data[i]
            next_period = trend_data[i + 1]
            
            # Calculate velocity (commits per period)
            prev_velocity = prev.get('commits', 0)
            curr_velocity = curr.get('commits', 0)
            
            # Detect significant change (>50% increase or decrease)
            if prev_velocity > 0:
                change_ratio = (curr_velocity - prev_velocity) / prev_velocity
                
                if abs(change_ratio) > 0.5:
                    changes.append({
                        'period': curr['period'],
                        'type': 'increase' if change_ratio > 0 else 'decrease',
                        'change_ratio': change_ratio,
                        'commits': curr_velocity
                    })
        
        return changes
    
    @staticmethod
    def calculate_stability_score(file_changes: List[Dict[str, Any]], 
                                   recent_days: int = 90) -> float:
        """
        Calculate overall codebase stability score.
        
        Lower churn in recent period = more stable.
        
        Args:
            file_changes: List of file changes with dates
            recent_days: Recent period to analyze
        
        Returns:
            Stability score (0-100), higher = more stable
        """
        if not file_changes:
            return 100.0  # No changes = stable
        
        now = datetime.now()
        recent_cutoff = now - timedelta(days=recent_days)
        
        recent_churn = 0
        total_churn = 0
        
        for change in file_changes:
            try:
                date = datetime.fromisoformat(change['commit_date'])
                churn = change.get('lines_added', 0) + change.get('lines_deleted', 0)
                
                total_churn += churn
                
                if date >= recent_cutoff:
                    recent_churn += churn
            except:
                continue
        
        if total_churn == 0:
            return 100.0
        
        # Lower recent churn ratio = more stable
        recent_ratio = recent_churn / total_churn
        stability = (1 - recent_ratio) * 100
        
        return max(0, min(100, stability))
