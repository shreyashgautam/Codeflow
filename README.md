# CodeFlow v2.0 - Enhanced Codebase Evolution Analyzer

<img src="https://img.shields.io/badge/Python-3.11+-blue.svg" alt="Python 3.11+">
<img src="https://img.shields.io/badge/Platform-macOS-lightgrey.svg" alt="macOS">
<img src="https://img.shields.io/badge/Version-2.0.0-green.svg" alt="Version 2.0">

**Software Evolution Intelligence + Security Scanner**

CodeFlow v2.0 analyzes Git repositories for evolution patterns AND scans for security issues - all in one tool.

---

## 🎉 What's New in v2.0

### ✅ Auto .gitignore Update
Automatically adds `.codeflow/` to `.gitignore` - no more accidental commits!

### 🔐 Security Scanner
- Detects API keys, passwords, tokens
- Scans AWS credentials, database URLs
- Identifies private keys, JWT tokens
- Masks sensitive values in output
- Recommends .env file usage

### 📝 Detailed Change Viewer
- View exact changes per file
- See additions/deletions with chunks
- Navigate change history
- Understand what changed when

### 🛡️ Pre-Commit Safety Check
- Run before committing to catch issues
- Scans for secrets automatically
- Checks high-risk files
- Prevents accidental secret commits

### 🔍 Filtered Analysis
- Analyze specific directories (frontend/backend)
- Filter by path patterns
- Focus on what matters

### 🚫 Smart File Exclusion
- Auto-excludes package-lock.json, node_modules
- Skips build files, dist folders
- Focuses on actual code

---

## 🚀 Quick Start

```bash
cd codeflow
pip3 install -e .

cd ~/projects/your-app
codeflow init                    # Auto-updates .gitignore!
codeflow security                # Find secrets
codeflow precommit               # Check before commit
codeflow filter src/             # Analyze frontend
codeflow changes src/App.tsx     # View file changes
```

---

## 📋 All Commands

| Command | Description |
|---------|-------------|
| `codeflow init` | Initialize analysis |
| `codeflow hotspots` | Find risky files |
| `codeflow security` **[NEW]** | Scan for secrets |
| `codeflow precommit` **[NEW]** | Pre-commit check |
| `codeflow changes <file>` **[NEW]** | View file history |
| `codeflow filter <path>` **[NEW]** | Analyze specific area |
| `codeflow churn --last 3m` | Churn analysis |
| `codeflow risk-score <path>` | Calculate risk |

---

## 🔐 Security Scanner

Detects:
- ✅ API keys (OpenAI, Stripe, etc.)
- ✅ AWS credentials
- ✅ Passwords and secrets  
- ✅ Database connection strings
- ✅ Private keys
- ✅ JWT tokens

```bash
codeflow security
```

**Example Output**:
```
🔐 Security Scan

⚠️  Found 3 potential secrets

Security Findings
┌──────────────────────┬──────┬────────────┬─────────────────┐
│ File                 │ Line │ Type       │ Value           │
├──────────────────────┼──────┼────────────┼─────────────────┤
│ src/config.ts        │  12  │ API Key    │ sk_t...ABC123   │
│ .env.backup          │  5   │ Secret Key │ a1b2...xyz9     │
└──────────────────────┴──────┴────────────┴─────────────────┘

🔧 Recommendations:
  1. Move all secrets to .env file
  2. Add .env to .gitignore
  3. Use process.env.VARIABLE_NAME
  4. Never commit API keys

⚠️  CRITICAL: Do NOT commit until secrets removed!
```

---

## 🛡️ Pre-Commit Check

Run before committing:

```bash
codeflow precommit
```

**Checks**:
- 🔐 Secrets in code
- ⚠️ High-risk files  
- 📁 .env compliance

**Example**:
```
🛡️  Pre-Commit Safety Check

⚙  Scanning for secrets...
  ✗ Found 2 potential secrets
⚙  Checking high-risk files...
  ⚠  3 critical-risk files detected

⚠️  ISSUES DETECTED
  • 🔐 2 potential secrets detected
  • ⚠️  3 critical-risk files

Recommendations:
  • Run codeflow security
  • Fix issues before committing
```

Add to git hooks:

```bash
# .git/hooks/pre-commit
#!/bin/bash
codeflow precommit
exit $?
```

---

## 📝 View File Changes

```bash
codeflow changes src/App.tsx
codeflow changes backend/api.py --limit 20
```

**Output**:
```
📝 Change History: src/App.tsx

Change #1 • a3b4c5d • John Doe
2025-02-07 • Added new feature
  +45 / -12

Change #2 • x1y2z3a • Jane Smith  
2025-02-05 • Refactored hooks
  +23 / -18
```

---

## 🔍 Filtered Analysis

Analyze specific areas:

```bash
codeflow filter src/              # Frontend
codeflow filter backend/          # Backend
codeflow filter src/components/   # Components
```

**Output**:
```
🔍 Filtered Analysis: src/components/

Found 45 files matching filter

Summary:
  • Total files: 45
  • Total churn: 12,456 lines
  • Average risk: 45.2/100
```

---

## 🎯 Typical Workflow

```bash
# 1. Initialize
cd ~/projects/my-app
codeflow init

# 2. Check security
codeflow security

# 3. Work on features...

# 4. Before commit
codeflow precommit

# 5. If issues
codeflow security
codeflow filter src/
codeflow changes src/App.tsx

# 6. Fix & commit
git commit -m "Fixed security issues"

# 7. Regular checks
codeflow hotspots          # Weekly
codeflow churn --last 1w   # Sprint review
```

---

## 📚 Full Documentation

See detailed docs:
- **README.md** (this file)
- **INSTALL.md** - Installation guide
- **QUICKSTART.md** - 5-minute start

---

## 🔒 Best Practices

### ✅ Good - Using .env

```javascript
// .env file
OPENAI_API_KEY=sk_test_abc123

// In code
const apiKey = process.env.OPENAI_API_KEY
```

### ❌ Bad - Hardcoded

```javascript
// Will be detected!
const apiKey = "sk_test_abc123"
```

---

## 📦 What's Included

- ✅ Complete source code (4,000+ lines)
- ✅ Security scanner module
- ✅ Change analyzer module
- ✅ 8 CLI commands (4 new)
- ✅ Smart file filtering
- ✅ Auto .gitignore updates
- ✅ Comprehensive docs

---

## 🔄 Upgrade from v1.0

```bash
pip3 uninstall codeflow
cd codeflow
pip3 install -e .

# Existing .codeflow/ databases work!
codeflow security     # New command
codeflow precommit    # New command
```

---

## 📝 Changelog

### v2.0.0

**New**:
- Security scanner
- Pre-commit checks
- Change viewer
- Filtered analysis
- Auto .gitignore
- Smart exclusions

**Improved**:
- Excludes package-lock.json
- Better UI
- Faster analysis

---

## 🎉 Summary

CodeFlow v2.0:

✅ Software Evolution Analysis  
✅ Security Scanning  
✅ Pre-Commit Checks  
✅ Detailed Change Views  
✅ Smart Filtering  
✅ Auto .gitignore  

**Perfect for preventing secret leaks and tracking code quality!**

---

**Get started now: `pip3 install -e . && codeflow init`** 🚀
