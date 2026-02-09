# CodeFlow v2.0 Quick Start

Get security scanning + evolution analysis in 5 minutes!

---

## 1️⃣ Install (30 seconds)

```bash
cd codeflow
pip3 install -e .
codeflow --version  # Should show 2.0.0
```

---

## 2️⃣ Initialize (1 minute)

```bash
cd ~/projects/your-app
codeflow init
```

**What happens**:
- ✅ Creates `.codeflow/codeflow.db`
- ✅ Updates `.gitignore` automatically
- ✅ Analyzes commit history
- ✅ Excludes package-lock.json, node_modules
- ✅ Calculates metrics

---

## 3️⃣ Security Scan (10 seconds) **[NEW]**

```bash
codeflow security
```

**Finds**:
- API keys
- Passwords
- Tokens
- AWS credentials
- Database URLs

---

## 4️⃣ Pre-Commit Check (5 seconds) **[NEW]**

```bash
# Before committing
codeflow precommit
```

**Checks**:
- 🔐 Secrets
- ⚠️ High-risk files
- 📁 .env compliance

---

## 5️⃣ Filtered Analysis (10 seconds) **[NEW]**

```bash
# Just frontend
codeflow filter src/

# Just backend
codeflow filter backend/

# Specific folder
codeflow filter src/components/
```

---

## 6️⃣ View Changes (10 seconds) **[NEW]**

```bash
codeflow changes src/App.tsx
```

---

## 📊 Real Example

```bash
$ cd ~/projects/my-app
$ codeflow init

🚀 Initializing CodeFlow v2.0
✓ Found git repository: my-app
✓ Updated .gitignore
✓ Database schema initialized

✅ Analysis Complete!

Total Commits:    2,451
File Changes:     8,932  
Unique Files:     423

$ codeflow security

🔐 Security Scan

⚠️  Found 2 potential secrets

Security Findings
┌──────────────────┬──────┬──────────┬───────────────┐
│ File             │ Line │ Type     │ Value         │
├──────────────────┼──────┼──────────┼───────────────┤
│ src/config.ts    │  12  │ API Key  │ sk_t...ABC123 │
│ backend/db.py    │  34  │ Password │ pass...****   │
└──────────────────┴──────┴──────────┴───────────────┘

🔧 Recommendations:
  1. Move secrets to .env file
  2. Use process.env.API_KEY

⚠️  CRITICAL: Fix before committing!

$ codeflow precommit

🛡️  Pre-Commit Safety Check

⚙  Scanning for secrets...
  ✗ Found 2 potential secrets

⚠️  ISSUES - Review before commit

$ # Fix issues...
$ codeflow precommit

✅ All checks passed - Safe to commit!
```

---

## 🎯 Daily Workflow

```bash
# Morning - check security
codeflow security

# Before each commit
codeflow precommit

# Weekly review
codeflow hotspots
codeflow churn --last 1w

# Focus on your changes
codeflow filter src/
codeflow changes src/NewFeature.tsx
```

---

## 💡 Pro Tips

1. **Add to git hooks** for automatic checks
2. **Use filter** to focus on your area
3. **Run security** before each push
4. **Check precommit** always before committing

---

## ❓ Common Questions

**Q: Do I need to re-run init?**  
A: Only after major changes or weekly

**Q: Where is data stored?**  
A: In `.codeflow/codeflow.db` (auto-added to .gitignore)

**Q: Are secrets uploaded?**  
A: No! 100% offline, all local

**Q: What if it detects .env.example?**  
A: Auto-skipped, no false positives

---

## 🚀 All Commands

```bash
codeflow init                # Initialize
codeflow security           # Scan secrets
codeflow precommit          # Pre-commit check
codeflow hotspots           # Find hotspots
codeflow filter src/        # Filtered analysis
codeflow changes <file>     # View changes
codeflow churn --last 3m    # Churn analysis
codeflow risk-score <path>  # Risk scores
```

---

**You're now ready! Start with `codeflow init`** 🎉
