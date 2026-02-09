# CodeFlow v2.1 - Complete User Manual

**🎯 Your Guide to Software Evolution Analysis & Security**

---

## 📖 Table of Contents

1. [Getting Started](#getting-started)
2. [Command Reference](#command-reference)
3. [Security Scanning](#security-scanning)
4. [Understanding Metrics](#understanding-metrics)
5. [Best Practices](#best-practices)
6. [Troubleshooting](#troubleshooting)
7. [Examples](#examples)

---

## 🚀 Getting Started

### Installation

```bash
# 1. Extract the ZIP file
unzip codeflow-v2.1.0-enhanced.zip
cd codeflow-enhanced

# 2. Install CodeFlow
pip3 install -e .

# 3. Verify installation
codeflow --version
# Output: codeflow, version 2.1.0
```

### First-Time Setup

```bash
# Navigate to your Git repository
cd ~/projects/your-app

# Initialize CodeFlow
codeflow init
```

**What `init` does**:
- ✅ Creates `.codeflow/codeflow.db` (SQLite database)
- ✅ Updates `.gitignore` with `.codeflow/` and `.env`
- ✅ Analyzes all Git commit history
- ✅ Calculates metrics (churn, frequency, risk)
- ✅ Excludes noise files (package-lock.json, node_modules, etc.)

---

## 📋 Command Reference

### 1. `codeflow init`

**Purpose**: Initialize CodeFlow for a repository

**Usage**:
```bash
codeflow init                        # Current directory
codeflow init --path /path/to/repo  # Specific path
codeflow init --max-commits 5000     # Limit analysis
```

**Output**:
```
🚀 Initializing CodeFlow v2.1

✓ Found git repository: my-app
✓ Updated .gitignore with .codeflow/ and .env
✓ Database schema initialized
✓ Repository registered (ID: 1)

⚙  Analyzing commit history...

✅ Analysis Complete!

Total Commits:         1,234
File Changes Analyzed: 4,567
Unique Files:          423
```

**When to re-run**:
- After major code changes
- Weekly for active projects
- Before important releases

---

### 2. `codeflow security`

**Purpose**: Scan for API keys, passwords, and secrets

**Usage**:
```bash
codeflow security                    # Scan current repo
codeflow security --path /path/repo  # Scan specific repo
```

**What it detects**:
- ✅ API keys (OpenAI, Stripe, Google, etc.)
- ✅ AWS credentials (Access keys, Secret keys)
- ✅ Passwords (hardcoded)
- ✅ Database connection strings
- ✅ Private keys (RSA, EC, DSA)
- ✅ JWT tokens
- ✅ OAuth tokens

**What it SKIPS** (safe files):
- `.env.example` ✓
- `.env.sample` ✓
- `test_*.py` ✓
- `mock_*.js` ✓
- `package-lock.json` ✓

**Example Output**:
```
🔐 Security Scan

⚠️  Found 2 potential secrets

Security Findings
┌──────────────────┬──────┬──────────┬───────────────┐
│ File             │ Line │ Type     │ Value         │
├──────────────────┼──────┼──────────┼───────────────┤
│ backend/config.py│  12  │ API Key  │ sk_t...ABC123 │
│ src/db.ts        │  34  │ Password │ pass...****   │
└──────────────────┴──────┴──────────┴───────────────┘

🔧 Recommendations:
  1. Move all secrets to .env file
  2. Add .env to .gitignore (already done!)
  3. Use process.env.VARIABLE_NAME
  4. Never commit API keys, passwords, or tokens

⚠️  CRITICAL: Do NOT commit these changes!
```

**What to do if secrets found**:
1. Move secrets to `.env` file
2. Update code to use environment variables
3. Remove secrets from git history if already committed
4. Re-run `codeflow security` to verify

---

### 3. `codeflow precommit`

**Purpose**: Safety check before committing

**Usage**:
```bash
codeflow precommit                   # Check current repo
codeflow precommit --path /path/repo # Check specific repo
```

**What it checks**:
- 🔐 Secrets in code
- ⚠️ High-risk files (risk score > 80)
- 📁 .env compliance

**Example - PASS**:
```
🛡️  Pre-Commit Safety Check

⚙  Scanning for secrets...
  ✓ No secrets detected
⚙  Checking high-risk files...
  ✓ No critical-risk files

✅ All checks passed - Safe to commit!
```

**Example - FAIL**:
```
🛡️  Pre-Commit Safety Check

⚙  Scanning for secrets...
  ✗ Found 2 potential secrets
⚙  Checking high-risk files...
  ⚠  3 critical-risk files detected

⚠️  ISSUES DETECTED - Review before committing:
  • 🔐 2 potential secrets detected
  • ⚠️  3 critical-risk files

Recommendations:
  • Run codeflow security to review secrets
  • Run codeflow hotspots to check risky files
  • Fix issues before committing
```

**Git Hook Integration**:

Create `.git/hooks/pre-commit`:
```bash
#!/bin/bash
codeflow precommit
exit $?
```

Make executable:
```bash
chmod +x .git/hooks/pre-commit
```

Now every `git commit` automatically checks for issues!

---

### 4. `codeflow hotspots`

**Purpose**: Find risky, unstable files

**Usage**:
```bash
codeflow hotspots                    # Top 20 hotspots
codeflow hotspots --limit 50         # Top 50 hotspots
```

**What is a hotspot?**
A file that has **both**:
- High change frequency (modified often)
- High code churn (many lines added/deleted)

**Example Output**:
```
🔥 Hotspot Analysis

Analyzing 423 files...

Top 20 Hotspot Files
┌──────┬─────────────────────────┬───────┬─────────┬─────────┬─────────┬──────┐
│ Rank │ File Path               │ Score │ Commits │ Churn   │ Authors │ Risk │
├──────┼─────────────────────────┼───────┼─────────┼─────────┼─────────┼──────┤
│ #1   │ src/api/routes.py       │ 0.92  │ 187     │ 12,451  │ 8       │ 84.2 │
│ #2   │ src/db/models.py        │ 0.88  │ 145     │ 9,823   │ 6       │ 78.9 │
│ #3   │ src/core/engine.py      │ 0.85  │ 201     │ 8,934   │ 12      │ 81.5 │
└──────┴─────────────────────────┴───────┴─────────┴─────────┴─────────┴──────┘

Summary:
  • Total churn in hotspots: 45,372 lines
  • Average churn per file: 9,074 lines
  • Average authors per file: 8
```

**What to do with hotspots**:
- **Risk > 80**: Refactor immediately
- **Risk 60-80**: Schedule refactoring
- **Risk 40-60**: Monitor closely
- **Many authors**: Improve documentation

---

### 5. `codeflow churn`

**Purpose**: Analyze code changes over time

**Usage**:
```bash
codeflow churn                       # Last 3 months (default)
codeflow churn --last 1w             # Last week
codeflow churn --last 1m             # Last month
codeflow churn --last 6m             # Last 6 months
codeflow churn --last 1y             # Last year
```

**Time formats**:
- `1w`, `2w` = weeks
- `1m`, `3m`, `6m` = months
- `1y`, `2y` = years
- `1d` = days (advanced)

**Example Output**:
```
📊 Churn Analysis

Period: 2025-11-07 to 2026-02-07

Top 20 Files by Churn
┌──────┬─────────────────────────┬────────┬───────────┬───────────┬─────────┐
│ Rank │ File Path               │ Churn  │ Additions │ Deletions │ Commits │
├──────┼─────────────────────────┼────────┼───────────┼───────────┼─────────┤
│ #1   │ src/App.tsx             │ 2,456  │ 1,789     │ 667       │ 23      │
│ #2   │ backend/api.py          │ 1,834  │ 1,234     │ 600       │ 18      │
└──────┴─────────────────────────┴────────┴───────────┴───────────┴─────────┘

Period Summary:
  • Total churn: 45,891 lines
  • Total additions: 28,432 lines
  • Total deletions: 17,459 lines
  • Net change: +10,973 lines
  • Total commits: 387
  • Files changed: 156
```

**Interpreting churn**:
- **High additions**: New features
- **High deletions**: Refactoring or removal
- **Equal add/delete**: Code changes without growth
- **Increasing trend**: Active development

---

### 6. `codeflow changes`

**Purpose**: View detailed change history

**Usage**:
```bash
# View changes for a specific file
codeflow changes src/App.tsx
codeflow changes backend/api.py

# View changes for a directory (shows all files)
codeflow changes src/
codeflow changes backend/

# Limit results
codeflow changes src/App.tsx --limit 20
```

**Example Output (File)**:
```
📝 Change History: src/App.tsx

Showing 3 most recent changes

Change #1 • a3b4c5d6 • John Doe
2026-02-07 15:30:00 • Added new authentication flow
  +45 / -12

Change #2 • x1y2z3a4 • Jane Smith
2026-02-05 10:15:00 • Refactored hooks usage
  +23 / -18

Change #3 • f9e8d7c6 • Bob Johnson
2026-02-03 14:20:00 • Fixed bug in form validation
  +5 / -3
```

**Example Output (Directory)**:
```
📝 Change History: backend/

Showing 2 most recent commits affecting this area

Commit #1 • 631ede5e • shreyashgautam
2026-02-08 15:24:37 • Updated API endpoints

  📄 backend/app/routers/auth.py
     +15 / -8

  📄 backend/app/main.py
     +5 / -2

Commit #2 • ca7544fa • shreyashgautam
2026-02-08 15:18:03 • Added database models

  📄 backend/app/models.py
     +50 / -0

  📄 backend/app/schemas.py
     +30 / -0
```

---

### 7. `codeflow filter`

**Purpose**: Analyze specific directories

**Usage**:
```bash
# Analyze frontend
codeflow filter src/
codeflow filter clarity-eye-ai/src/

# Analyze backend
codeflow filter backend/
codeflow filter api/

# Analyze specific folder
codeflow filter src/components/
codeflow filter backend/routers/
```

**Example Output**:
```
🔍 Filtered Analysis: backend/

Found 10 files matching filter

Files in: backend/
┌──────┬─────────────────────────┬──────┬─────────┬───────┬─────────┐
│ Rank │ File Path               │ Risk │ Commits │ Churn │ Authors │
├──────┼─────────────────────────┼──────┼─────────┼───────┼─────────┤
│ #1   │ app/routers/auth.py     │ 77.9 │ 1       │ 75    │ 1       │
│ #2   │ app/core/firebase.py    │ 76.2 │ 1       │ 31    │ 1       │
│ #3   │ app/main.py             │ 76.2 │ 1       │ 30    │ 1       │
└──────┴─────────────────────────┴──────┴─────────┴───────┴─────────┘

Summary for backend/:
  • Total files: 10
  • Total churn: 199 lines
  • Average risk: 75.8/100
```

**Use cases**:
- Focus on your work area
- Compare frontend vs backend risk
- Analyze specific modules
- Review PR changes

---

### 8. `codeflow risk-score`

**Purpose**: Calculate risk for a directory

**Usage**:
```bash
codeflow risk-score src/
codeflow risk-score backend/
codeflow risk-score .                # Entire repo
```

**Example Output**:
```
⚠️  Risk Score Analysis

Analyzing 45 files in: src/components/

Risk Assessment: src/components/
┌─────────────────────┬──────┬──────────┬─────────┬───────┬─────────┐
│ File Path           │ Risk │ Category │ Commits │ Churn │ Authors │
├─────────────────────┼──────┼──────────┼─────────┼───────┼─────────┤
│ Button.tsx          │ 78.3 │ HIGH     │ 45      │ 1,234 │ 5       │
│ Modal.tsx           │ 72.1 │ HIGH     │ 38      │ 987   │ 4       │
│ Form.tsx            │ 45.2 │ MEDIUM   │ 23      │ 456   │ 3       │
└─────────────────────┴──────┴──────────┴─────────┴───────┴─────────┘

Risk Distribution:
  🔴 CRITICAL: 0 files
  🟠 HIGH:     2 files
  🟡 MEDIUM:   12 files
  🟢 LOW:      28 files
  ⚪ MINIMAL:  3 files
```

---

## 🔐 Security Scanning

### How It Works

CodeFlow uses **regex patterns** to detect common secret patterns:

```python
# ❌ WILL BE DETECTED
API_KEY = "sk_test_abc123xyz789"
password = "mySecretPass123"
mongodb://user:pass@localhost:27017

# ✅ WILL NOT BE DETECTED (proper usage)
API_KEY = process.env.API_KEY
password = os.getenv('DB_PASSWORD')
dbUrl = process.env.DATABASE_URL
```

### Patterns Detected

| Type | Pattern | Example |
|------|---------|---------|
| API Keys | `api_key = "..."` | OpenAI, Stripe, Google |
| AWS Keys | `AKIA[0-9A-Z]{16}` | AWS Access Keys |
| Passwords | `password = "..."` | Any hardcoded password |
| Tokens | `token = "..."` | Auth tokens, Bearer tokens |
| Private Keys | `-----BEGIN PRIVATE KEY-----` | RSA, EC, DSA keys |
| DB URLs | `mongodb://...` | Database connection strings |
| JWT | `eyJ...` | JWT tokens |

### Safe Files (Auto-Skipped)

- `.env.example` ✓
- `.env.sample` ✓
- `test_*.py` ✓
- `test_*.js` ✓
- `mock_*.py` ✓
- `*_test.go` ✓
- `package-lock.json` ✓

### Best Practices

#### 1. Use .env File

Create `.env`:
```bash
# API Keys
OPENAI_API_KEY=sk_test_abc123
STRIPE_SECRET_KEY=sk_test_xyz789

# Database
DATABASE_URL=postgresql://user:pass@localhost/db
REDIS_URL=redis://localhost:6379

# Auth
JWT_SECRET=your_secret_here
SESSION_SECRET=another_secret
```

Add to `.gitignore`:
```
.env
.env.local
.env.*.local
```

#### 2. Use Environment Variables

**Node.js/JavaScript**:
```javascript
// Load .env
require('dotenv').config();

// Use variables
const apiKey = process.env.OPENAI_API_KEY;
const dbUrl = process.env.DATABASE_URL;
```

**Python**:
```python
import os
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv('OPENAI_API_KEY')
db_url = os.getenv('DATABASE_URL')
```

**Go**:
```go
import "os"

apiKey := os.Getenv("OPENAI_API_KEY")
```

#### 3. Example Files

Create `.env.example` with placeholder values:
```bash
# API Keys
OPENAI_API_KEY=your_openai_key_here
STRIPE_SECRET_KEY=your_stripe_key_here

# Database
DATABASE_URL=postgresql://user:pass@localhost/dbname
```

This is **safe to commit** and shows others what variables are needed.

---

## 📊 Understanding Metrics

### 1. Code Churn

**Definition**: Total lines added + deleted

**Formula**: 
```
Churn = ΣLines Added + ΣLines Deleted
```

**Example**:
- Commit 1: +50, -20 → Churn = 70
- Commit 2: +30, -15 → Churn = 45
- **Total Churn**: 115

**What it means**:
- High churn = Lots of changes
- Increasing churn = Growing instability
- Churn without growth = Refactoring/instability

### 2. Change Frequency

**Definition**: Number of commits touching a file

**What it indicates**:
- High frequency = Active development area
- Very high frequency = Possible hotspot
- Many authors + high frequency = Coordination issues

### 3. Risk Score (0-100)

**Formula**:
```
Risk = 0.25×Frequency + 0.30×Recency + 
       0.20×Authors + 0.25×Churn

Where:
- Frequency = Commits / Max Commits (normalized)
- Recency = exp(-Days Since Last Change / 90)
- Authors = Unique Authors / Max Authors (normalized)
- Churn = Total Churn / Max Churn (normalized)
```

**Score Ranges**:
- **80-100**: CRITICAL - Immediate attention
- **60-80**: HIGH - Schedule refactoring
- **40-60**: MEDIUM - Monitor closely
- **20-40**: LOW - Stable
- **0-20**: MINIMAL - Very stable

### 4. Hotspot Score (0-1)

**Formula**:
```
Hotspot = 0.5×(Frequency/MaxFreq) + 
          0.5×(Churn/MaxChurn)
```

**What it means**:
- Score > 0.8 = Critical hotspot
- Score 0.6-0.8 = High priority
- Score < 0.4 = Low concern

---

## 💡 Best Practices

### Daily Workflow

```bash
# Morning check
codeflow security

# Before starting work
codeflow filter src/
codeflow hotspots --limit 10

# Before each commit
codeflow precommit

# After fixing issues
codeflow security  # Verify no secrets
git add .
git commit -m "Your message"
```

### Weekly Review

```bash
# Check hotspots
codeflow hotspots

# Review week's churn
codeflow churn --last 1w

# Check team's work
codeflow filter backend/
codeflow filter frontend/
```

### Before Release

```bash
# Full security scan
codeflow security

# Check critical files
codeflow hotspots --limit 20
codeflow risk-score src/
codeflow risk-score backend/

# Review changes
codeflow churn --last 1m
```

### Code Review

```bash
# Check PR files
codeflow filter feature/new-module/

# Review specific files
codeflow changes src/NewFeature.tsx
codeflow risk-score src/
```

---

## 🐛 Troubleshooting

### Issue: "Not a git repository"

**Solution**:
```bash
# Ensure you're in a Git repo
git status

# Or specify path
codeflow init --path /path/to/repo
```

### Issue: "No files found matching filter"

**Cause**: Path doesn't match any files in database

**Solutions**:
```bash
# Check exact path in database
codeflow hotspots

# Try without leading ./
codeflow filter backend/    # ✓
codeflow filter ./backend/  # ✗

# Re-run init if files not indexed
codeflow init
```

### Issue: Security scan fails

**Possible causes**:
- Permission errors on some files
- Binary files being scanned

**Solution**:
Already handled! Scanner skips problematic files automatically.

### Issue: "No activity in period" for churn

**Cause**: Your commits are outside the date range

**Solution**:
```bash
# Use longer period
codeflow churn --last 6m
codeflow churn --last 1y

# Tool will auto-show all data if period is empty
```

### Issue: Changes not showing files

**For directories**:
```bash
# Correct usage
codeflow changes backend/     # Shows all files
codeflow changes src/         # Shows all files

# For specific file
codeflow changes src/App.tsx  # Shows file changes
```

---

## 📚 Examples

### Example 1: New Project Onboarding

```bash
cd ~/projects/new-project

# 1. Initialize
codeflow init

# 2. Check security
codeflow security

# 3. Understand risky areas
codeflow hotspots

# 4. Check each area
codeflow filter src/
codeflow filter backend/
```

### Example 2: Pre-Release Checklist

```bash
# 1. Security audit
codeflow security

# 2. Check critical files
codeflow hotspots --limit 10

# 3. Review last month
codeflow churn --last 1m

# 4. Check each module
codeflow risk-score src/
codeflow risk-score backend/
codeflow risk-score tests/
```

### Example 3: Code Review

```bash
# 1. Check PR area
codeflow filter feature/auth-module/

# 2. Review specific changes
codeflow changes src/auth/Login.tsx
codeflow changes backend/routers/auth.py

# 3. Check risk
codeflow risk-score feature/auth-module/
```

### Example 4: Technical Debt Analysis

```bash
# 1. Find hotspots
codeflow hotspots --limit 20

# 2. Analyze trends
codeflow churn --last 6m

# 3. Check each hotspot
codeflow changes src/api/routes.py
codeflow changes src/db/models.py

# 4. Plan refactoring
codeflow risk-score src/api/
codeflow risk-score src/db/
```

---

## 🎯 Quick Reference

```bash
# Initialize
codeflow init

# Security
codeflow security
codeflow precommit

# Analysis
codeflow hotspots
codeflow churn --last 3m
codeflow risk-score src/

# Detailed views
codeflow changes src/App.tsx
codeflow filter backend/

# Help
codeflow --help
codeflow <command> --help
```

---

## 📞 Need Help?

- **Installation issues**: See INSTALL.md
- **Quick start**: See QUICKSTART.md  
- **All features**: See README.md
- **Bug reports**: Check CHANGELOG.md

---

**Made with ❤️ for better code quality and security**

**Version**: 2.1.0  
**Platform**: macOS  
**License**: MIT
