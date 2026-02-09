"""
Hotspot detection and analysis.

Hotspots are files that are both frequently changed and have high churn.
These represent the most unstable and risky parts of the codebase.
"""

from typing import Dict, List, Any
from ..metrics.frequency import FrequencyAnalyzer
from ..metrics.churn import ChurnCalculator


class HotspotAnalyzer:
    """Analyzes and identifies hotspot files."""
    
    @staticmethod
    def identify_hotspots(file_metrics: List[Dict[str, Any]], 
                          top_n: int = 20) -> List[Dict[str, Any]]:
        """
        Identify top hotspot files.
        
        Combines frequency and churn to find truly problematic files.
        
        Args:
            file_metrics: List of file metric records
            top_n: Number of top hotspots to return
        
        Returns:
            List of hotspot records with scores
        """
        if not file_metrics:
            return []
        
        # Extract frequency and churn
        frequency = {m['file_path']: m.get('total_commits', 0) for m in file_metrics}
        churn = {m['file_path']: m.get('total_churn', 0) for m in file_metrics}
        
        # Calculate hotspot scores
        hotspot_scores = FrequencyAnalyzer.identify_hotspots(frequency, churn)
        
        # Create enriched hotspot records
        hotspots = []
        
        for metric in file_metrics:
            file_path = metric['file_path']
            
            hotspots.append({
                'file_path': file_path,
                'hotspot_score': hotspot_scores.get(file_path, 0),
                'total_commits': metric.get('total_commits', 0),
                'total_churn': metric.get('total_churn', 0),
                'unique_authors': metric.get('unique_authors', 0),
                'last_commit_date': metric.get('last_commit_date', ''),
                'risk_score': metric.get('risk_score', 0)
            })
        
        # Sort by hotspot score
        hotspots.sort(key=lambda x: x['hotspot_score'], reverse=True)
        
        return hotspots[:top_n]
    
    @staticmethod
    def categorize_hotspots(hotspots: List[Dict[str, Any]]) -> Dict[str, List[Dict[str, Any]]]:
        """
        Categorize hotspots into severity levels.
        
        Args:
            hotspots: List of hotspot records
        
        Returns:
            Dictionary with categorized hotspots
        """
        if not hotspots:
            return {
                'critical': [],
                'high': [],
                'medium': [],
                'low': []
            }
        
        # Calculate percentiles
        scores = [h['hotspot_score'] for h in hotspots]
        max_score = max(scores) if scores else 1
        
        categorized = {
            'critical': [],
            'high': [],
            'medium': [],
            'low': []
        }
        
        for hotspot in hotspots:
            score = hotspot['hotspot_score']
            normalized = score / max_score if max_score > 0 else 0
            
            if normalized >= 0.8:
                categorized['critical'].append(hotspot)
            elif normalized >= 0.6:
                categorized['high'].append(hotspot)
            elif normalized >= 0.4:
                categorized['medium'].append(hotspot)
            else:
                categorized['low'].append(hotspot)
        
        return categorized
    
    @staticmethod
    def get_hotspot_summary(hotspots: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Generate summary statistics for hotspots.
        
        Args:
            hotspots: List of hotspot records
        
        Returns:
            Summary dictionary
        """
        if not hotspots:
            return {
                'total_hotspots': 0,
                'total_churn': 0,
                'total_commits': 0,
                'avg_churn': 0,
                'avg_commits': 0,
                'avg_authors': 0
            }
        
        total_churn = sum(h['total_churn'] for h in hotspots)
        total_commits = sum(h['total_commits'] for h in hotspots)
        total_authors = sum(h['unique_authors'] for h in hotspots)
        
        return {
            'total_hotspots': len(hotspots),
            'total_churn': total_churn,
            'total_commits': total_commits,
            'avg_churn': total_churn // len(hotspots),
            'avg_commits': total_commits // len(hotspots),
            'avg_authors': total_authors // len(hotspots)
        }
