"""
CLI command implementations for CodeFlow.

Each command is a separate function that can be called from main.py.
"""

import os
import sys
from datetime import datetime, timedelta
from typing import Optional
from pathlib import Path

from rich.console import Console
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.panel import Panel
from rich.syntax import Syntax
from rich import box

from ..storage.database import Database
from ..git_parser.repository import GitRepository
from ..git_parser.parser import GitLogParser
from ..metrics.risk import RiskScoreCalculator
from ..analysis.hotspots import HotspotAnalyzer
from ..analysis.trends import TrendAnalyzer
from ..analysis.changes import ChangeAnalyzer
from ..utils.helpers import format_number, parse_time_window, truncate_string
from ..utils.security import SecurityScanner


console = Console()


def init_command(repo_path: Optional[str] = None, max_commits: int = 10000):
    """
    Initialize CodeFlow for a repository.
    
    Args:
        repo_path: Path to git repository (defaults to current directory)
        max_commits: Maximum number of commits to process
    """
    console.print("\n[bold blue]🚀 Initializing CodeFlow v2.4[/bold blue]\n")
    
    try:
        # Validate repository
        repo = GitRepository(repo_path)
        repo_name = repo.get_repository_name()
        
        console.print(f"[green]✓[/green] Found git repository: [bold]{repo_name}[/bold]")
        console.print(f"[dim]  Path: {repo.repo_path}[/dim]\n")
        
        # Auto-update .gitignore
        _update_gitignore(repo.repo_path)
        
        # Initialize database
        db = Database()
        db.initialize_schema()
        
        console.print("[green]✓[/green] Database schema initialized")
        
        # Insert repository record
        repo_id = db.insert_repository(repo.repo_path, repo_name)
        console.print(f"[green]✓[/green] Repository registered (ID: {repo_id})\n")
        
        # Extract commit history
        console.print("[yellow]⚙[/yellow]  Analyzing commit history...\n")
        
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console
        ) as progress:
            task = progress.add_task("Extracting commits and file changes...", total=None)
            
            # Get commits with file statistics
            log_output = repo.get_all_commits_with_stats(max_count=max_commits)
            
            # Parse combined output
            from ..git_parser.parser import GitLogParser
            commits_with_changes = GitLogParser.parse_combined_log_with_stats(log_output)
            
            progress.update(task, description=f"Found {len(commits_with_changes)} commits")
            
            # Prepare data for bulk insert
            commit_records = []
            file_change_records = []
            
            for commit_data in commits_with_changes:
                commit_records.append({
                    'sha': commit_data['sha'],
                    'author_name': commit_data['author_name'],
                    'author_email': commit_data['author_email'],
                    'commit_date': commit_data['commit_date'],
                    'message': commit_data['message']
                })
                
                # Filter file changes (exclude package-lock.json, etc.)
                filtered_changes = GitLogParser.filter_code_files(
                    commit_data.get('file_changes', [])
                )
                
                for file_change in filtered_changes:
                    file_change_records.append({
                        'commit_sha': commit_data['sha'],
                        'file_path': file_change['file_path'],
                        'lines_added': file_change['lines_added'],
                        'lines_deleted': file_change['lines_deleted'],
                        'change_type': file_change['change_type'],
                        'old_path': file_change.get('old_path')
                    })
            
            # Bulk insert
            progress.update(task, description="Storing commits...")
            db.bulk_insert_commits(commit_records, repo_id)
            
            progress.update(task, description="Storing file changes...")
            db.bulk_insert_file_changes(file_change_records)
            
            # Compute metrics
            progress.update(task, description="Computing file metrics...")
            db.compute_file_metrics(repo_id)
            
            # Calculate risk scores
            progress.update(task, description="Calculating risk scores...")
            file_metrics = db.get_file_metrics(repo_id)
            risk_scores = RiskScoreCalculator.calculate_risk_scores(file_metrics)
            db.update_risk_scores(repo_id, risk_scores)
        
        # Summary
        console.print("\n[bold green]✅ Analysis Complete![/bold green]\n")
        
        summary_table = Table(show_header=False, box=box.SIMPLE)
        summary_table.add_column("Metric", style="cyan")
        summary_table.add_column("Value", style="bold")
        
        summary_table.add_row("Total Commits", format_number(len(commit_records)))
        summary_table.add_row("File Changes Analyzed", format_number(len(file_change_records)))
        summary_table.add_row("Unique Files", format_number(len(file_metrics)))
        
        console.print(summary_table)
        
        console.print(f"\n[dim]Database location: {db.db_path}[/dim]")
        console.print(f"[dim].gitignore updated with .codeflow/[/dim]\n")
        
        console.print("\n[bold]Next steps:[/bold]")
        console.print("  • Run [cyan]codeflow hotspots[/cyan] to find risky files")
        console.print("  • Run [cyan]codeflow security[/cyan] to scan for secrets")
        console.print("  • Run [cyan]codeflow changes <file>[/cyan] to view detailed changes")
        console.print("  • Run [cyan]codeflow risk-score <path>[/cyan] to assess specific areas\n")
        
        db.close()
        
    except ValueError as e:
        console.print(f"\n[bold red]❌ Error:[/bold red] {e}\n")
        sys.exit(1)
    except Exception as e:
        console.print(f"\n[bold red]❌ Unexpected error:[/bold red] {e}\n")
        sys.exit(1)


def _update_gitignore(repo_path: str):
    """Auto-update .gitignore to exclude .codeflow directory and .env files."""
    gitignore_path = os.path.join(repo_path, '.gitignore')
    
    try:
        existing_content = ""
        existing_lines = []
        
        if os.path.exists(gitignore_path):
            with open(gitignore_path, 'r') as f:
                existing_content = f.read()
                existing_lines = existing_content.split('\n')
        
        # Check what needs to be added
        needs_codeflow = '.codeflow' not in existing_content and '.codeflow/' not in existing_content
        needs_env = '.env' not in existing_content
        
        lines_to_add = []
        
        if needs_codeflow:
            lines_to_add.extend([
                '',
                '# CodeFlow analysis database',
                '.codeflow/',
            ])
        
        if needs_env:
            lines_to_add.extend([
                '',
                '# Environment variables (secrets)',
                '.env',
                '.env.local',
                '.env.*.local',
            ])
        
        if lines_to_add:
            # Write updates
            with open(gitignore_path, 'a') as f:
                if existing_content and not existing_content.endswith('\n'):
                    f.write('\n')
                f.write('\n'.join(lines_to_add) + '\n')
            
            added_items = []
            if needs_codeflow:
                added_items.append('.codeflow/')
            if needs_env:
                added_items.append('.env')
            
            console.print(f"[green]✓[/green] Updated .gitignore with {', '.join(added_items)}")
        else:
            console.print("[green]✓[/green] .gitignore already configured")
            
    except Exception as e:
        console.print(f"[yellow]⚠[/yellow]  Could not update .gitignore: {e}")


def hotspots_command(repo_path: Optional[str] = None, limit: int = 20):
    """
    Display hotspot files (high churn + high frequency).
    
    Args:
        repo_path: Path to git repository (defaults to current directory)
        limit: Number of top hotspots to display
    """
    console.print("\n[bold blue]🔥 Hotspot Analysis[/bold blue]\n")
    
    try:
        # Load database
        db = Database()
        
        if repo_path is None:
            repo_path = os.getcwd()
        
        repo_data = db.get_repository(repo_path)
        
        if not repo_data:
            console.print("[bold red]❌ Repository not initialized[/bold red]")
            console.print("Run [cyan]codeflow init[/cyan] first.\n")
            sys.exit(1)
        
        repo_id = repo_data['id']
        
        # Get file metrics
        file_metrics = db.get_file_metrics(repo_id, order_by='total_churn')
        
        if not file_metrics:
            console.print("[yellow]⚠[/yellow]  No file metrics found.\n")
            sys.exit(0)
        
        # Identify hotspots
        hotspots = HotspotAnalyzer.identify_hotspots(file_metrics, top_n=limit)
        
        # Display results
        console.print(f"[dim]Analyzing {len(file_metrics)} files...[/dim]\n")
        
        # Risk explanation panel
        console.print(Panel(
            "[bold]Understanding Risk Scores:[/bold]\n\n"
            "Risk is calculated from 4 factors:\n"
            "• [yellow]Change Frequency[/yellow] (25%): How often file is modified\n"
            "• [cyan]Recency[/cyan] (30%): Recent changes are riskier\n"
            "• [green]Authors[/green] (20%): More authors = coordination complexity\n"
            "• [magenta]Churn[/magenta] (25%): Total lines added + deleted\n\n"
            "[bold]Risk Categories:[/bold]\n"
            "🔴 80-100: CRITICAL - Immediate refactoring needed\n"
            "🟠 60-80:  HIGH - Schedule for refactoring\n"
            "🟡 40-60:  MEDIUM - Monitor closely\n"
            "🟢 20-40:  LOW - Stable, low risk\n"
            "⚪ 0-20:   MINIMAL - Very stable",
            title="📊 Risk Score Guide",
            border_style="cyan"
        ))
        
        console.print()
        
        table = Table(
            title=f"Top {limit} Hotspot Files",
            box=box.ROUNDED,
            show_lines=False
        )
        
        table.add_column("Rank", style="cyan", width=6)
        table.add_column("File Path", style="white")
        table.add_column("Hotspot Score", justify="right", style="yellow")
        table.add_column("Commits", justify="right", style="blue")
        table.add_column("Churn", justify="right", style="magenta")
        table.add_column("Authors", justify="right", style="green")
        table.add_column("Risk", justify="right")
        
        for idx, hotspot in enumerate(hotspots, 1):
            risk_score = hotspot['risk_score']
            risk_color = RiskScoreCalculator.get_risk_color(risk_score)
            risk_category = RiskScoreCalculator.categorize_risk(risk_score)
            
            # Add emoji for risk level
            if risk_score >= 80:
                risk_emoji = "🔴"
            elif risk_score >= 60:
                risk_emoji = "🟠"
            elif risk_score >= 40:
                risk_emoji = "🟡"
            elif risk_score >= 20:
                risk_emoji = "🟢"
            else:
                risk_emoji = "⚪"
            
            table.add_row(
                f"#{idx}",
                truncate_string(hotspot['file_path'], 60),
                f"{hotspot['hotspot_score']:.2f}",
                format_number(hotspot['total_commits']),
                format_number(hotspot['total_churn']),
                str(hotspot['unique_authors']),
                f"{risk_emoji} [{risk_color}]{risk_score:.1f}[/{risk_color}]"
            )
        
        console.print(table)
        
        # Summary
        summary = HotspotAnalyzer.get_hotspot_summary(hotspots)
        
        console.print(f"\n[bold]Summary:[/bold]")
        console.print(f"  • Total churn in hotspots: {format_number(summary['total_churn'])} lines")
        console.print(f"  • Average churn per file: {format_number(summary['avg_churn'])} lines")
        console.print(f"  • Average authors per file: {summary['avg_authors']}")
        
        # Risk distribution
        critical = sum(1 for h in hotspots if h['risk_score'] >= 80)
        high = sum(1 for h in hotspots if 60 <= h['risk_score'] < 80)
        medium = sum(1 for h in hotspots if 40 <= h['risk_score'] < 60)
        
        if critical > 0:
            console.print(f"\n[bold red]⚠️  {critical} CRITICAL risk files need immediate attention![/bold red]")
        if high > 0:
            console.print(f"[bold yellow]⚠️  {high} HIGH risk files should be refactored soon[/bold yellow]")
        
        console.print()
        
        db.close()
        
    except Exception as e:
        console.print(f"\n[bold red]❌ Error:[/bold red] {e}\n")
        sys.exit(1)


def churn_command(repo_path: Optional[str] = None, last: str = "3m"):
    """
    Analyze code churn over a time period.
    
    Args:
        repo_path: Path to git repository (defaults to current directory)
        last: Time window (e.g., "3m" = 3 months, "1y" = 1 year)
    """
    console.print("\n[bold blue]📊 Churn Analysis[/bold blue]\n")
    
    try:
        # Parse time window
        time_delta = parse_time_window(last)
        
        if not time_delta:
            console.print(f"[bold red]❌ Invalid time window:[/bold red] {last}")
            console.print("Use format: 1w (week), 1m (month), 3m, 6m, 1y (year)\n")
            sys.exit(1)
        
        # Load database
        db = Database()
        
        if repo_path is None:
            repo_path = os.getcwd()
        
        repo_data = db.get_repository(repo_path)
        
        if not repo_data:
            console.print("[bold red]❌ Repository not initialized[/bold red]")
            console.print("Run [cyan]codeflow init[/cyan] first.\n")
            sys.exit(1)
        
        repo_id = repo_data['id']
        
        # Calculate date range
        end_date = datetime.now()
        start_date = end_date - time_delta
        
        console.print(f"[dim]Period: {start_date.strftime('%Y-%m-%d')} to {end_date.strftime('%Y-%m-%d')}[/dim]\n")
        
        # Get churn data - use None for dates if we want all data
        churn_data = db.get_churn_by_file(repo_id, start_date, end_date)
        
        # If no data in period, try getting all data
        if not churn_data:
            console.print("[yellow]⚠[/yellow]  No activity in this specific period.")
            console.print("[dim]Showing all available activity...[/dim]\n")
            churn_data = db.get_churn_by_file(repo_id, None, None)
        
        if not churn_data:
            console.print("[yellow]⚠[/yellow]  No file changes found in repository.\n")
            sys.exit(0)
        
        # Display top files by churn
        table = Table(
            title=f"Top 20 Files by Churn",
            box=box.ROUNDED
        )
        
        table.add_column("Rank", style="cyan", width=6)
        table.add_column("File Path", style="white")
        table.add_column("Churn", justify="right", style="yellow")
        table.add_column("Additions", justify="right", style="green")
        table.add_column("Deletions", justify="right", style="red")
        table.add_column("Commits", justify="right", style="blue")
        
        for idx, item in enumerate(churn_data[:20], 1):
            table.add_row(
                f"#{idx}",
                truncate_string(item['file_path'], 60),
                format_number(item['churn']),
                format_number(item['additions']),
                format_number(item['deletions']),
                str(item['commit_count'])
            )
        
        console.print(table)
        
        # Summary statistics
        total_churn = sum(item['churn'] for item in churn_data)
        total_additions = sum(item['additions'] for item in churn_data)
        total_deletions = sum(item['deletions'] for item in churn_data)
        total_commits = sum(item['commit_count'] for item in churn_data)
        
        console.print(f"\n[bold]Period Summary:[/bold]")
        console.print(f"  • Total churn: {format_number(total_churn)} lines")
        console.print(f"  • Total additions: [green]{format_number(total_additions)}[/green] lines")
        console.print(f"  • Total deletions: [red]{format_number(total_deletions)}[/red] lines")
        console.print(f"  • Net change: {format_number(total_additions - total_deletions)} lines")
        console.print(f"  • Total commits: {format_number(total_commits)}")
        console.print(f"  • Files changed: {format_number(len(churn_data))}\n")
        
        db.close()
        
    except Exception as e:
        console.print(f"\n[bold red]❌ Error:[/bold red] {e}\n")
        sys.exit(1)


def risk_score_command(path: str, repo_path: Optional[str] = None):
    """
    Calculate risk scores for files in a directory.
    
    Args:
        path: Directory path to analyze
        repo_path: Path to git repository (defaults to current directory)
    """
    console.print(f"\n[bold blue]⚠️  Risk Score Analysis: {path}[/bold blue]\n")
    
    try:
        # Load database
        db = Database()
        
        if repo_path is None:
            repo_path = os.getcwd()
        
        repo_data = db.get_repository(repo_path)
        
        if not repo_data:
            console.print("[bold red]❌ Repository not initialized[/bold red]")
            console.print("Run [cyan]codeflow init[/cyan] first.\n")
            sys.exit(1)
        
        repo_id = repo_data['id']
        
        # Get files matching path prefix
        files = db.get_files_by_path_prefix(repo_id, path)
        
        if not files:
            console.print(f"[yellow]⚠[/yellow]  No files found matching: {path}\n")
            sys.exit(0)
        
        console.print(f"[dim]Analyzing {len(files)} files in: {path}[/dim]\n")
        
        # Risk calculation explanation
        console.print(Panel(
            "[bold]How Risk Score is Calculated:[/bold]\n\n"
            "Risk = [yellow]Frequency[/yellow](25%) + [cyan]Recency[/cyan](30%) + [green]Authors[/green](20%) + [magenta]Churn[/magenta](25%)\n\n"
            "[yellow]Frequency[/yellow]: Commits ÷ Max commits in repo (normalized)\n"
            "  • 1 commit = Low frequency\n"
            "  • 10+ commits = High frequency\n\n"
            "[cyan]Recency[/cyan]: exp(-Days since last change ÷ 90)\n"
            "  • Changed today = 100% recency\n"
            "  • Changed 90 days ago = 37% recency\n"
            "  • Changed 1 year ago = ~1% recency\n\n"
            "[green]Authors[/green]: Unique authors ÷ Max authors\n"
            "  • 1 author = Low coordination\n"
            "  • 5+ authors = High coordination\n\n"
            "[magenta]Churn[/magenta]: (Lines added + deleted) ÷ Max churn\n"
            "  • 100 lines = Low churn\n"
            "  • 1000+ lines = High churn\n\n"
            "[bold]Why files show HIGH risk with just 1 commit:[/bold]\n"
            "• [cyan]Recency is 30%[/cyan] of score\n"
            "• Files changed TODAY get ~30 points from recency alone\n"
            "• NEW files get 75+ score (recent + first commit)\n"
            "• This is NORMAL for new projects!\n\n"
            "[dim]Risk decreases over time as files stabilize[/dim]",
            title="📊 Risk Calculation Formula",
            border_style="cyan"
        ))
        
        console.print()
        
        # Display results
        table = Table(
            title=f"Risk Assessment: {path}",
            box=box.ROUNDED
        )
        
        table.add_column("File Path", style="white")
        table.add_column("Risk", justify="right")
        table.add_column("Category", justify="center")
        table.add_column("Commits", justify="right", style="blue")
        table.add_column("Churn", justify="right", style="magenta")
        table.add_column("Authors", justify="right", style="green")
        table.add_column("Age", justify="right", style="cyan")
        
        # Sort by risk score
        files.sort(key=lambda x: x['risk_score'], reverse=True)
        
        from ..utils.helpers import get_relative_time
        
        for file_data in files:
            risk_score = file_data['risk_score']
            risk_color = RiskScoreCalculator.get_risk_color(risk_score)
            risk_category = RiskScoreCalculator.categorize_risk(risk_score)
            
            # Relative path (remove the search prefix)
            display_path = file_data['file_path']
            if display_path.startswith(path):
                display_path = display_path[len(path):].lstrip('/')
            
            # Age
            age = get_relative_time(file_data['last_commit_date']) if file_data['last_commit_date'] else 'unknown'
            
            table.add_row(
                truncate_string(display_path, 50),
                f"[{risk_color}]{risk_score:.1f}[/{risk_color}]",
                f"[{risk_color}]{risk_category}[/{risk_color}]",
                format_number(file_data['total_commits']),
                format_number(file_data['total_churn']),
                str(file_data['unique_authors']),
                age
            )
        
        console.print(table)
        
        # Risk distribution
        risk_distribution = {
            'CRITICAL': 0,
            'HIGH': 0,
            'MEDIUM': 0,
            'LOW': 0,
            'MINIMAL': 0
        }
        
        for file_data in files:
            category = RiskScoreCalculator.categorize_risk(file_data['risk_score'])
            risk_distribution[category] += 1
        
        console.print(f"\n[bold]Risk Distribution:[/bold]")
        console.print(f"  🔴 CRITICAL: {risk_distribution['CRITICAL']} files")
        console.print(f"  🟠 HIGH:     {risk_distribution['HIGH']} files")
        console.print(f"  🟡 MEDIUM:   {risk_distribution['MEDIUM']} files")
        console.print(f"  🟢 LOW:      {risk_distribution['LOW']} files")
        console.print(f"  ⚪ MINIMAL:  {risk_distribution['MINIMAL']} files")
        
        # Explanation for new projects
        if risk_distribution['HIGH'] + risk_distribution['CRITICAL'] > len(files) * 0.5:
            console.print(f"\n[yellow]ℹ️  Note:[/yellow] Many HIGH risk files is [bold]normal for new/recent projects[/bold]")
            console.print(f"   • Files changed recently get high recency scores")
            console.print(f"   • Risk will decrease as files stabilize over time")
            console.print(f"   • Focus on files with [bold]HIGH churn[/bold] or [bold]MANY authors[/bold]")
        
        console.print()
        
        db.close()
        
    except Exception as e:
        console.print(f"\n[bold red]❌ Error:[/bold red] {e}\n")
        sys.exit(1)


def security_command(repo_path: Optional[str] = None):
    """
    Scan repository for potential secrets and security issues.
    
    Args:
        repo_path: Path to git repository (defaults to current directory)
    """
    console.print("\n[bold blue]🔐 Security Scan[/bold blue]\n")
    
    try:
        if repo_path is None:
            repo_path = os.getcwd()
        
        console.print(f"[dim]Scanning: {repo_path}[/dim]")
        console.print(f"[dim]Mode: Git-tracked files only (respects .gitignore)[/dim]\n")
        
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console
        ) as progress:
            task = progress.add_task("Scanning for secrets...", total=None)
            
            # Scan directory (only Git-tracked files)
            findings = SecurityScanner.scan_directory(repo_path, respect_gitignore=True)
            
            # Group by file to reduce duplicates
            findings_by_file = {}
            for finding in findings:
                file_key = finding['file']
                if file_key not in findings_by_file:
                    findings_by_file[file_key] = []
                findings_by_file[file_key].append(finding)
            
            # Limit findings per file to avoid spam
            filtered_findings = []
            for file_path, file_findings in findings_by_file.items():
                # Group by type
                by_type = {}
                for f in file_findings:
                    ftype = f['type']
                    if ftype not in by_type:
                        by_type[ftype] = []
                    by_type[ftype].append(f)
                
                # Take only first 2 of each type per file
                for ftype, type_findings in by_type.items():
                    filtered_findings.extend(type_findings[:2])
            
            progress.update(task, description=f"Found {len(filtered_findings)} potential issues")
        
        if not filtered_findings:
            console.print("[bold green]✅ No secrets detected![/bold green]")
            console.print("\n[dim]All sensitive data appears to be properly secured.[/dim]")
            console.print("[dim]Scanned only Git-tracked files (.gitignore respected)[/dim]\n")
            return
        
        # Display findings
        console.print(f"\n[bold red]⚠️  Found {len(filtered_findings)} potential secrets[/bold red]\n")
        console.print("[dim]Note: Only scanned Git-tracked files (ignores .venv, node_modules, etc.)[/dim]\n")
        
        # Group by file for better display
        console.print("[bold]Files with potential secrets:[/bold]\n")
        
        for file_path in sorted(findings_by_file.keys())[:20]:  # Top 20 files
            file_findings = findings_by_file[file_path]
            
            # Shorten file path
            display_path = file_path.replace(repo_path, '')
            if display_path.startswith('/'):
                display_path = display_path[1:]
            
            console.print(f"\n📄 [cyan]{truncate_string(display_path, 70)}[/cyan]")
            
            # Group by type
            by_type = {}
            for f in file_findings:
                ftype = f['type']
                if ftype not in by_type:
                    by_type[ftype] = []
                by_type[ftype].append(f)
            
            for ftype, type_findings in by_type.items():
                type_name = ftype.replace('_', ' ').title()
                console.print(f"   • {type_name}: {len(type_findings)} instances")
                
                # Show first instance with line number
                first = type_findings[0]
                console.print(f"     [dim]Line {first['line']}: {first['masked_value']}[/dim]")
        
        # Summary by type
        console.print("\n[bold]Summary by Type:[/bold]\n")
        
        type_counts = {}
        for finding in filtered_findings:
            ftype = finding['type']
            type_counts[ftype] = type_counts.get(ftype, 0) + 1
        
        for ftype, count in sorted(type_counts.items(), key=lambda x: x[1], reverse=True):
            type_name = ftype.replace('_', ' ').title()
            console.print(f"  • {type_name}: {count}")
        
        # Recommendations
        console.print("\n[bold]🔧 Recommendations:[/bold]\n")
        console.print("  1. Move all secrets to [cyan].env[/cyan] file")
        console.print("  2. Add [cyan].env[/cyan] to .gitignore (auto-added by init)")
        console.print("  3. Use [cyan]process.env.VARIABLE_NAME[/cyan] or [cyan]os.getenv()[/cyan]")
        console.print("  4. Never commit API keys, passwords, or tokens")
        console.print("  5. Review each file listed above\n")
        
        # Critical warning
        if len(filtered_findings) > 0:
            console.print(Panel(
                "[bold red]⚠️  CRITICAL: Do NOT commit these changes until secrets are removed![/bold red]\n\n"
                "Run [cyan]codeflow security[/cyan] again after moving secrets to .env",
                border_style="red",
                title="Security Alert"
            ))
        
    except Exception as e:
        console.print(f"\n[bold red]❌ Error:[/bold red] {e}\n")
        import traceback
        console.print(f"[dim]{traceback.format_exc()}[/dim]")
        sys.exit(1)


def changes_command(file_path: str, repo_path: Optional[str] = None, limit: int = 10):
    """
    View detailed changes for a specific file or directory.
    
    Args:
        file_path: Path to file or directory to analyze
        repo_path: Path to git repository (defaults to current directory)
        limit: Number of recent changes to show
    """
    console.print(f"\n[bold blue]📝 Change History: {file_path}[/bold blue]\n")
    
    try:
        repo = GitRepository(repo_path)
        
        # Check if it's a directory or file
        full_path = os.path.join(repo.repo_path, file_path.lstrip('./'))
        
        if os.path.isdir(full_path) or file_path.endswith('/'):
            # Show all files changed in this directory
            _show_directory_changes(repo, file_path, limit)
        else:
            # Show changes for specific file
            _show_file_changes(repo, file_path, limit)
    
    except ValueError as e:
        console.print(f"\n[bold red]❌ Error:[/bold red] {e}\n")
        sys.exit(1)
    except Exception as e:
        console.print(f"\n[bold red]❌ Unexpected error:[/bold red] {e}\n")
        sys.exit(1)


def _show_file_changes(repo: GitRepository, file_path: str, limit: int):
    """Show changes for a specific file."""
    analyzer = ChangeAnalyzer(repo)
    
    # Get file changes
    changes = analyzer.get_file_changes(file_path, limit=limit)
    
    if not changes:
        console.print(f"[yellow]⚠[/yellow]  No changes found for: {file_path}\n")
        sys.exit(0)
    
    console.print(f"[dim]Showing {len(changes)} most recent changes[/dim]\n")
    
    # Display each change
    for idx, change in enumerate(changes, 1):
        # Header
        header = f"Change #{idx} • {change['sha']} • {change['author']}"
        console.print(f"\n[bold cyan]{header}[/bold cyan]")
        console.print(f"[dim]{change['date']} • {change['message'][:60]}...[/dim]")
        
        diff = change['diff']
        
        # Stats
        stats = f"[green]+{diff['additions']}[/green] / [red]-{diff['deletions']}[/red]"
        console.print(f"  {stats}")
        
        console.print()


def _show_directory_changes(repo: GitRepository, dir_path: str, limit: int):
    """Show all files changed in a directory."""
    # Get all commits
    log_output = repo.get_commit_log(max_count=limit)
    
    if not log_output:
        console.print(f"[yellow]⚠[/yellow]  No changes found\n")
        sys.exit(0)
    
    from ..git_parser.parser import GitLogParser
    commits = GitLogParser.parse_commit_log(log_output)
    
    console.print(f"[dim]Showing {len(commits)} most recent commits affecting this area[/dim]\n")
    
    # For each commit, get files changed
    for idx, commit in enumerate(commits, 1):
        # Get files changed in this commit
        stat_output = repo.get_commit_stats(commit['sha'])
        file_changes = GitLogParser.parse_numstat(stat_output)
        
        # Filter by directory
        dir_prefix = dir_path.lstrip('./')
        relevant_files = [
            f for f in file_changes 
            if f['file_path'].startswith(dir_prefix)
        ]
        
        if relevant_files:
            # Header
            header = f"Commit #{idx} • {commit['sha'][:8]} • {commit['author_name']}"
            console.print(f"\n[bold cyan]{header}[/bold cyan]")
            console.print(f"[dim]{commit['commit_date']} • {commit['message'][:60]}...[/dim]\n")
            
            # Show files changed
            for file_change in relevant_files:
                file_name = file_change['file_path']
                added = file_change['lines_added']
                deleted = file_change['lines_deleted']
                
                stats = f"[green]+{added}[/green] / [red]-{deleted}[/red]"
                console.print(f"  📄 {file_name}")
                console.print(f"     {stats}\n")


def precommit_command(repo_path: Optional[str] = None):
    """
    Pre-commit safety check - run before committing.
    
    Args:
        repo_path: Path to git repository (defaults to current directory)
    """
    console.print("\n[bold blue]🛡️  Pre-Commit Safety Check[/bold blue]\n")
    
    try:
        if repo_path is None:
            repo_path = os.getcwd()
        
        issues = []
        
        # 1. Security scan
        console.print("[yellow]⚙[/yellow]  Scanning for secrets...")
        findings = SecurityScanner.scan_directory(repo_path)
        
        if findings:
            issues.append(f"🔐 {len(findings)} potential secrets detected")
            console.print(f"  [red]✗[/red] Found {len(findings)} potential secrets")
        else:
            console.print("  [green]✓[/green] No secrets detected")
        
        # 2. Check high-risk files
        console.print("[yellow]⚙[/yellow]  Checking high-risk files...")
        
        db = Database()
        repo_data = db.get_repository(repo_path)
        
        if repo_data:
            repo_id = repo_data['id']
            file_metrics = db.get_file_metrics(repo_id, order_by='risk_score', limit=10)
            
            critical_files = [
                f for f in file_metrics 
                if f['risk_score'] >= 80
            ]
            
            if critical_files:
                issues.append(f"⚠️  {len(critical_files)} critical-risk files")
                console.print(f"  [yellow]⚠[/yellow]  {len(critical_files)} critical-risk files detected")
            else:
                console.print("  [green]✓[/green] No critical-risk files")
        
        # Summary
        console.print()
        
        if issues:
            console.print(Panel(
                "[bold red]⚠️  ISSUES DETECTED - Review before committing:[/bold red]\n\n" + 
                "\n".join(f"  • {issue}" for issue in issues),
                border_style="red",
                title="Pre-Commit Check Failed"
            ))
            console.print("\n[bold]Recommendations:[/bold]")
            console.print("  • Run [cyan]codeflow security[/cyan] to review secrets")
            console.print("  • Run [cyan]codeflow hotspots[/cyan] to check risky files")
            console.print("  • Fix issues before committing\n")
            sys.exit(1)
        else:
            console.print(Panel(
                "[bold green]✅ All checks passed - Safe to commit![/bold green]",
                border_style="green",
                title="Pre-Commit Check Passed"
            ))
            console.print()
        
        db.close()
        
    except Exception as e:
        console.print(f"\n[bold yellow]⚠ Warning:[/bold yellow] {e}\n")
        console.print("[dim]Proceeding with caution...[/dim]\n")


def filter_command(path_filter: str, repo_path: Optional[str] = None, limit: int = 20):
    """
    Analyze only files matching a specific path filter.
    
    Args:
        path_filter: Path filter (e.g., 'src/', 'backend/', '*.tsx')
        repo_path: Path to git repository (defaults to current directory)
        limit: Number of results to show
    """
    console.print(f"\n[bold blue]🔍 Filtered Analysis: {path_filter}[/bold blue]\n")
    
    try:
        db = Database()
        
        if repo_path is None:
            repo_path = os.getcwd()
        
        repo_data = db.get_repository(repo_path)
        
        if not repo_data:
            console.print("[bold red]❌ Repository not initialized[/bold red]")
            console.print("Run [cyan]codeflow init[/cyan] first.\n")
            sys.exit(1)
        
        repo_id = repo_data['id']
        
        # Get filtered files
        files = db.get_files_by_path_prefix(repo_id, path_filter)
        
        if not files:
            console.print(f"[yellow]⚠[/yellow]  No files found matching: {path_filter}\n")
            sys.exit(0)
        
        console.print(f"[dim]Found {len(files)} files matching filter[/dim]\n")
        
        # Display results
        table = Table(
            title=f"Files in: {path_filter}",
            box=box.ROUNDED
        )
        
        table.add_column("Rank", style="cyan", width=6)
        table.add_column("File Path", style="white")
        table.add_column("Risk", justify="right")
        table.add_column("Commits", justify="right", style="blue")
        table.add_column("Churn", justify="right", style="magenta")
        table.add_column("Authors", justify="right", style="green")
        
        # Sort by risk score
        files.sort(key=lambda x: x['risk_score'], reverse=True)
        
        for idx, file_data in enumerate(files[:limit], 1):
            risk_score = file_data['risk_score']
            risk_color = RiskScoreCalculator.get_risk_color(risk_score)
            
            # Remove filter prefix for display
            display_path = file_data['file_path']
            if display_path.startswith(path_filter):
                display_path = display_path[len(path_filter):].lstrip('/')
            
            table.add_row(
                f"#{idx}",
                truncate_string(display_path, 50),
                f"[{risk_color}]{risk_score:.1f}[/{risk_color}]",
                format_number(file_data['total_commits']),
                format_number(file_data['total_churn']),
                str(file_data['unique_authors'])
            )
        
        console.print(table)
        
        # Summary
        total_churn = sum(f['total_churn'] for f in files)
        avg_risk = sum(f['risk_score'] for f in files) / len(files)
        
        console.print(f"\n[bold]Summary for {path_filter}:[/bold]")
        console.print(f"  • Total files: {len(files)}")
        console.print(f"  • Total churn: {format_number(total_churn)} lines")
        console.print(f"  • Average risk: {avg_risk:.1f}/100\n")
        
        db.close()
        
    except Exception as e:
        console.print(f"\n[bold red]❌ Error:[/bold red] {e}\n")
        sys.exit(1)
