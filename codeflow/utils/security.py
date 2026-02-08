"""
Security scanner for detecting secrets in code.
Identifies API keys, passwords, tokens, and other sensitive data.
"""

import re
import os
from typing import List, Dict, Any, Set
from pathlib import Path


class SecurityScanner:
    """Scans files for potential secrets and sensitive data."""
    
    # Patterns for common secrets
    PATTERNS = {
        'api_key': [
            r'(?i)(api[_-]?key|apikey|API_KEY)["\']?\s*[:=]\s*["\']([a-zA-Z0-9_\-]{20,})["\']',
            r'sk_live_[a-zA-Z0-9]{24,}',  # Stripe live keys
            r'sk_test_[a-zA-Z0-9]{24,}',  # Stripe test keys
        ],
        'aws_key': [
            r'(AKIA[0-9A-Z]{16})',
            r'(?i)(aws[_-]?access[_-]?key[_-]?id|AWS_ACCESS_KEY_ID)["\']?\s*[:=]\s*["\']([A-Z0-9]{20})["\']',
        ],
        'secret_key': [
            r'(?i)(secret[_-]?key|secretkey|SECRET_KEY)["\']?\s*[:=]\s*["\']([a-zA-Z0-9_\-]{20,})["\']',
        ],
        'password': [
            r'(?i)(password|PASSWORD|passwd)["\']?\s*[:=]\s*["\']([^"\']{8,})["\']',
        ],
        'token': [
            r'(?i)(bearer|auth[_-]?token|access[_-]?token|ACCESS_TOKEN)["\']?\s*[:=]\s*["\']([a-zA-Z0-9_\-\.]{20,})["\']',
            r'(ghp_[a-zA-Z0-9]{36})',  # GitHub personal token
            r'(gho_[a-zA-Z0-9]{36})',  # GitHub OAuth token
        ],
        'private_key': [
            r'-----BEGIN (RSA |EC |DSA |OPENSSH )?PRIVATE KEY-----',
        ],
        'database_url': [
            r'(?i)(postgres|postgresql|mysql)://[a-zA-Z0-9]+:[^@\s]+@[a-zA-Z0-9\.\-]+:[0-9]+/[a-zA-Z0-9_\-]+',
            r'(?i)(DATABASE_URL|DB_URL)["\']?\s*[:=]\s*["\']([^"\']+://[^"\']+)["\']',
        ],
        'jwt': [
            r'eyJ[a-zA-Z0-9_-]{10,}\.eyJ[a-zA-Z0-9_-]{10,}\.[a-zA-Z0-9_-]{10,}',
        ],
        'firebase_key': [
            r'AIza[a-zA-Z0-9_\-]{35}',  # Firebase API keys
            r'(?i)(FIREBASE_API_KEY)["\']?\s*[:=]\s*["\']([^"\']+)["\']',
        ],
        'generic_key': [
            r'(?i)(KEY|key)["\']?\s*[:=]\s*["\']([a-zA-Z0-9_\-]{32,})["\']',
        ]
    }
    
    # Files to always skip
    SKIP_FILES = {
        'package-lock.json',
        'yarn.lock',
        'composer.lock',
        'Gemfile.lock',
        'poetry.lock',
        '.codeflow.db',
        '.git',
        '.env.example',
        '.env.sample',
        'test_',  # Test files prefix
        'mock_',  # Mock data files
    }
    
    @staticmethod
    def scan_file(file_path: str, content: str = None) -> List[Dict[str, Any]]:
        """
        Scan a file for secrets.
        
        Args:
            file_path: Path to file
            content: File content (optional, will read if not provided)
        
        Returns:
            List of findings with type, line, and masked value
        """
        # Skip certain files
        file_name = Path(file_path).name
        if any(skip in file_name for skip in SecurityScanner.SKIP_FILES):
            return []
        
        # Read content if not provided
        if content is None:
            try:
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
            except:
                return []
        
        findings = []
        lines = content.split('\n')
        
        for secret_type, patterns in SecurityScanner.PATTERNS.items():
            for pattern in patterns:
                for line_num, line in enumerate(lines, 1):
                    matches = re.finditer(pattern, line)
                    
                    for match in matches:
                        # Extract the secret value
                        if len(match.groups()) > 1:
                            secret_value = match.group(2)
                        else:
                            secret_value = match.group(1)
                        
                        # Mask the secret
                        masked_value = SecurityScanner._mask_secret(secret_value)
                        
                        findings.append({
                            'file': file_path,
                            'line': line_num,
                            'type': secret_type,
                            'masked_value': masked_value,
                            'context': line.strip()[:80]
                        })
        
        return findings
    
    @staticmethod
    def _mask_secret(secret: str) -> str:
        """Mask a secret value for display."""
        if len(secret) <= 8:
            return '***'
        
        # Show first 4 and last 4 characters
        return f"{secret[:4]}...{secret[-4:]}"
    
    @staticmethod
    def scan_directory(directory: str, 
                       extensions: Set[str] = None,
                       respect_gitignore: bool = True) -> List[Dict[str, Any]]:
        """
        Scan all files in a directory.
        
        Args:
            directory: Directory path
            extensions: File extensions to scan (default: common code files)
            respect_gitignore: Only scan Git-tracked files (default: True)
        
        Returns:
            List of all findings
        """
        if extensions is None:
            extensions = {
                '.py', '.js', '.jsx', '.ts', '.tsx', '.java', '.go',
                '.rb', '.php', '.env', '.yaml', '.yml', '.json', '.xml',
                '.sh', '.bash', '.zsh', '.sql', '.conf', '.config'
            }
        
        all_findings = []
        
        # Get Git-tracked files if respecting gitignore
        if respect_gitignore:
            tracked_files = SecurityScanner._get_git_tracked_files(directory)
            if not tracked_files:
                return []
            
            # Scan only tracked files
            for file_path in tracked_files:
                full_path = os.path.join(directory, file_path)
                if not os.path.exists(full_path):
                    continue
                
                # Check extension
                if Path(full_path).suffix in extensions:
                    try:
                        findings = SecurityScanner.scan_file(full_path)
                        if findings:
                            all_findings.extend(findings)
                    except Exception:
                        continue
        else:
            # Old behavior - scan everything
            dir_path = Path(directory)
            try:
                for file_path in dir_path.rglob('*'):
                    if file_path.is_file() and file_path.suffix in extensions:
                        try:
                            findings = SecurityScanner.scan_file(str(file_path))
                            if findings:
                                all_findings.extend(findings)
                        except Exception:
                            continue
            except Exception:
                pass
        
        return all_findings
    
    @staticmethod
    def _get_git_tracked_files(directory: str) -> List[str]:
        """
        Get list of Git-tracked files (respects .gitignore).
        
        Args:
            directory: Repository directory
        
        Returns:
            List of relative file paths that are tracked by Git
        """
        import subprocess
        
        try:
            # Run git ls-files to get tracked files
            result = subprocess.run(
                ['git', 'ls-files'],
                cwd=directory,
                capture_output=True,
                text=True,
                check=True
            )
            
            # Split output into list of files
            files = [f.strip() for f in result.stdout.split('\n') if f.strip()]
            return files
        except subprocess.CalledProcessError:
            # Not a git repo or git not available
            return []
        except Exception:
            return []
    
    @staticmethod
    def check_env_usage(content: str) -> Dict[str, Any]:
        """
        Check if secrets are properly using environment variables.
        
        Returns:
            Dictionary with hardcoded secrets and env var usage
        """
        env_pattern = r'process\.env\.|os\.environ|ENV\[|getenv\('
        has_env_usage = bool(re.search(env_pattern, content))
        
        # Check for hardcoded values
        hardcoded_patterns = [
            r'(?i)(api[_-]?key|secret|password|token)\s*=\s*["\'][^"\']{10,}["\']',
        ]
        
        hardcoded_count = 0
        for pattern in hardcoded_patterns:
            hardcoded_count += len(re.findall(pattern, content))
        
        return {
            'uses_env_vars': has_env_usage,
            'hardcoded_secrets': hardcoded_count
        }
