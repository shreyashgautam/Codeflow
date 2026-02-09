"""
Risk score calculation engine.

Temporal Risk Score combines:
1. Change frequency (how often modified)
2. Recency (recently changed files are riskier)
3. Author diversity (many authors = coordination risk)
4. Churn magnitude (instability indicator)

This is based on software evolution research principles.
"""

from typing import Dict, List, Any
from datetime import datetime, timedelta
import math


class RiskScoreCalculator:
    """Calculates temporal risk scores for files."""
    
    # Default weights for risk factors
    DEFAULT_WEIGHTS = {
        'frequency': 0.25,
        'recency': 0.30,
        'authors': 0.20,
        'churn': 0.25
    }
    
    @staticmethod
    def calculate_risk_scores(file_metrics: List[Dict[str, Any]], 
                               weights: Dict[str, float] = None) -> Dict[str, float]:
        """
        Calculate comprehensive risk scores for files.
        
        Args:
            file_metrics: List of file metric records from database
            weights: Custom weights for risk factors (optional)
        
        Returns:
            Dictionary mapping file_path to risk score (0-100)
        """
        if not file_metrics:
            return {}
        
        if weights is None:
            weights = RiskScoreCalculator.DEFAULT_WEIGHTS
        
        # Normalize weights
        total_weight = sum(weights.values())
        normalized_weights = {k: v / total_weight for k, v in weights.items()}
        
        # Extract max values for normalization
        max_commits = max((m.get('total_commits', 0) for m in file_metrics), default=1)
        max_churn = max((m.get('total_churn', 0) for m in file_metrics), default=1)
        max_authors = max((m.get('unique_authors', 0) for m in file_metrics), default=1)
        
        # Calculate recency scores
        now = datetime.now()
        recency_scores = {}
        
        for metric in file_metrics:
            last_commit = metric.get('last_commit_date')
            if last_commit:
                try:
                    last_date = datetime.fromisoformat(last_commit)
                    days_ago = (now - last_date).days
                    
                    # Exponential decay: recent changes are riskier
                    # Score decreases by half every 90 days
                    recency_score = math.exp(-days_ago / 90)
                    recency_scores[metric['file_path']] = recency_score
                except:
                    recency_scores[metric['file_path']] = 0.0
            else:
                recency_scores[metric['file_path']] = 0.0
        
        # Calculate final risk scores
        risk_scores = {}
        
        for metric in file_metrics:
            file_path = metric['file_path']
            
            # Normalize each component (0-1)
            freq_score = metric.get('total_commits', 0) / max_commits
            churn_score = metric.get('total_churn', 0) / max_churn
            author_score = metric.get('unique_authors', 0) / max_authors
            recency_score = recency_scores[file_path]
            
            # Weighted combination
            risk_score = (
                normalized_weights['frequency'] * freq_score +
                normalized_weights['recency'] * recency_score +
                normalized_weights['authors'] * author_score +
                normalized_weights['churn'] * churn_score
            )
            
            # Scale to 0-100
            risk_scores[file_path] = risk_score * 100
        
        return risk_scores
    
    @staticmethod
    def calculate_recency_score(last_commit_date: str) -> float:
        """
        Calculate recency score for a single file.
        
        Args:
            last_commit_date: ISO format date string
        
        Returns:
            Recency score (0-1), higher = more recent
        """
        try:
            last_date = datetime.fromisoformat(last_commit_date)
            now = datetime.now()
            days_ago = (now - last_date).days
            
            # Exponential decay
            return math.exp(-days_ago / 90)
        except:
            return 0.0
    
    @staticmethod
    def categorize_risk(risk_score: float) -> str:
        """
        Categorize risk score into levels.
        
        Args:
            risk_score: Risk score (0-100)
        
        Returns:
            Risk category string
        """
        if risk_score >= 80:
            return "CRITICAL"
        elif risk_score >= 60:
            return "HIGH"
        elif risk_score >= 40:
            return "MEDIUM"
        elif risk_score >= 20:
            return "LOW"
        else:
            return "MINIMAL"
    
    @staticmethod
    def get_risk_color(risk_score: float) -> str:
        """
        Get color code for risk score (for terminal display).
        
        Args:
            risk_score: Risk score (0-100)
        
        Returns:
            Color name for rich library
        """
        if risk_score >= 80:
            return "red"
        elif risk_score >= 60:
            return "orange1"
        elif risk_score >= 40:
            return "yellow"
        elif risk_score >= 20:
            return "green"
        else:
            return "bright_green"
    
    @staticmethod
    def calculate_technical_debt_proxy(file_metrics: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Calculate technical debt proxy indicators.
        
        Technical debt signals:
        - High churn without proportional additions (refactoring churn)
        - Files with repeated edits in short time periods
        - Files with high author diversity (coordination overhead)
        
        Args:
            file_metrics: List of file metric records
        
        Returns:
            Dictionary with debt indicators
        """
        if not file_metrics:
            return {
                'high_churn_low_growth': [],
                'refactoring_candidates': [],
                'coordination_overhead': []
            }
        
        high_churn_low_growth = []
        refactoring_candidates = []
        coordination_overhead = []
        
        for metric in file_metrics:
            churn = metric.get('total_churn', 0)
            additions = metric.get('total_additions', 0)
            deletions = metric.get('total_deletions', 0)
            authors = metric.get('unique_authors', 0)
            commits = metric.get('total_commits', 0)
            
            # High churn but low net growth = refactoring/instability
            if churn > 0:
                net_growth = additions - deletions
                growth_ratio = net_growth / churn if churn > 0 else 0
                
                if growth_ratio < 0.2 and churn > 500:  # Mostly deletions/changes
                    refactoring_candidates.append({
                        'file_path': metric['file_path'],
                        'churn': churn,
                        'growth_ratio': growth_ratio
                    })
            
            # High author diversity relative to commits = coordination issue
            if commits > 0 and authors > 0:
                author_ratio = authors / commits
                
                if author_ratio > 0.5 and authors >= 5:  # Many different authors
                    coordination_overhead.append({
                        'file_path': metric['file_path'],
                        'authors': authors,
                        'commits': commits,
                        'author_ratio': author_ratio
                    })
        
        return {
            'refactoring_candidates': sorted(
                refactoring_candidates,
                key=lambda x: x['churn'],
                reverse=True
            )[:10],
            'coordination_overhead': sorted(
                coordination_overhead,
                key=lambda x: x['authors'],
                reverse=True
            )[:10]
        }
