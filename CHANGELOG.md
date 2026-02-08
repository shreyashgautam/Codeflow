# CodeFlow Changelog

## v2.4.0 - ULTIMATE FIX: .env Management + Risk Clarity (2025-02-08)

### 🔥 CRITICAL FIXES

#### 1. .env ALWAYS Added to .gitignore
**Problem**: .env not being added, secrets getting committed
**Solution**: Fixed logic to ALWAYS add .env entries

```bash
# After init, .gitignore will have:
.env
.env.local
.env.*.local
```

#### 2. Better Secret Detection
**Problem**: Secrets in committed files not detected
**Solution**: Improved patterns to catch more real secrets

```python
# Now detects:
FIREBASE_API_KEY=AIzaSy...
DATABASE_URL=postgres://...
SECRET_KEY=abc123...
API_KEY=sk_test_...
```

#### 3. Risk Calculation Explained
**Problem**: Users confused why files show HIGH risk
**Solution**: Added detailed explanation panel

```
Why 1 commit = 75+ risk?

Recency (30% weight):
• Changed TODAY = ~30 points
• Changed this week = ~25 points
• Changed 90 days ago = ~10 points

NEW files naturally have high scores!
This is NORMAL - risk decreases over time.
```

---

## Previous Versions

### v2.3.0 - Respects .gitignore
- Only scans Git-tracked files
- No .venv/node_modules spam

### v2.2.0 - Better Security UI
- Grouped findings
- Visual indicators

### v2.1.0 - Bug Fixes
- Complete manual
- Crash fixes

### v2.0.0 - Enhanced Features
- Security scanner
- Pre-commit checks

### v1.0.0 - Initial Release
- Basic analysis
