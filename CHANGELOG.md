# CodeFlow Changelog

## v2.3.0 - Respect .gitignore (2025-02-08)

### 🔥 CRITICAL FIX

**Security Scanner Now Respects .gitignore!**

#### Problem (v2.2):
- Scanned ALL files including `.venv/`, `node_modules/`
- Showed 45+ false positives from dependencies
- Overwhelming and confusing output

#### Solution (v2.3):
- **Only scans Git-tracked files** (committed files)
- Automatically respects `.gitignore`
- No more `.venv` or `node_modules` spam!

### 📊 Before vs After

**Before (v2.2)**:
```
Found 45 potential secrets

📄 backend/.venv/lib/python3.12/site-packages/...  ❌
📄 backend/.venv/lib/python3.12/site-packages/...  ❌
📄 clarity-eye-ai/node_modules/@hookform/...      ❌
📄 clarity-eye-ai/node_modules/@hookform/...      ❌
...40 more from dependencies...
```

**After (v2.3)**:
```
Scanning: /path/to/repo
Mode: Git-tracked files only (respects .gitignore)

✅ No secrets detected!

All sensitive data appears to be properly secured.
Scanned only Git-tracked files (.gitignore respected)
```

OR if secrets found in **actual code**:
```
Found 3 potential secrets

📄 backend/app/core/config.py  ✅ (Your actual code)
   • Secret Key: 1 instance

📄 src/lib/firebase.ts  ✅ (Your actual code)
   • Firebase Key: 1 instance
```

### ✨ Implementation

#### New Method: `_get_git_tracked_files()`
```python
# Uses: git ls-files
# Returns: Only committed files
# Respects: .gitignore completely
```

#### Smart Scanning
- Runs `git ls-files` to get tracked files
- Only scans those files
- Ignores everything in `.gitignore`:
  - `.venv/`
  - `node_modules/`
  - `dist/`, `build/`
  - `.env` (if in .gitignore)
  - All dependency directories

### 🎯 Impact

**Files Scanned**:
- Before: 10,000+ files (including all dependencies)
- After: ~100 files (only your actual code)

**Scan Time**:
- Before: 5-10 seconds
- After: <1 second

**False Positives**:
- Before: 90%+ from dependencies
- After: Only real issues in your code

### 📝 Updated Messages

#### Success (No Secrets):
```
✅ No secrets detected!

All sensitive data appears to be properly secured.
Scanned only Git-tracked files (.gitignore respected)
```

#### With Secrets Found:
```
Found 3 potential secrets

Note: Only scanned Git-tracked files 
      (ignores .venv, node_modules, etc.)
```

---

## v2.2.0 - Security Scanner Fix + Risk Explanation (2025-02-08)

### Improvements
- Better security patterns
- Risk explanation panel
- Grouped findings by file
- Visual risk indicators (emojis)

---

## v2.1.0 - Bug Fixes (2025-02-08)

### Fixes
- Security scanner crashes
- .env.example handling
- Churn data display
- Complete user manual

---

## v2.0.0 - Enhanced Features (2025-02-08)

### New
- Security scanner
- Pre-commit checks
- Filtered analysis
- Change viewer

---

## v1.0.0 - Initial Release (2025-02-07)

### Features
- Hotspot detection
- Churn analysis
- Risk scoring

---

**Current Version**: 2.3.0  
**Critical Fix**: Respects .gitignore (no more dependency spam!)  
**Platform**: macOS  
**License**: MIT
