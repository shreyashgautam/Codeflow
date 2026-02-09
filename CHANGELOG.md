# CodeFlow Changelog

## v2.2.0 - Security Scanner Fix + Risk Explanation (2025-02-08)

### 🐛 Critical Fixes

#### Security Scanner Improvements
- **Fixed false positives**: Improved regex patterns to reduce noise
- **Better grouping**: Groups findings by file and type
- **Cleaner output**: Shows summary instead of overwhelming list
- **Smart filtering**: Limits to 2 instances per type per file
- **File-based display**: Organized by file for easier review

#### Risk Score Explanation
- **Added explanation panel**: Shows what each factor means
- **Visual risk categories**: Color-coded with emojis (🔴🟠🟡🟢⚪)
- **Clear interpretation**: Explains risk levels (CRITICAL, HIGH, etc.)
- **Actionable summary**: Tells you how many critical files found

### ✨ Improvements

#### Security Command
**Before**:
```
Found 121 potential secrets (overwhelming)
Connection String: *** (line 669)
Connection String: *** (line 670)
...hundreds more...
```

**After**:
```
Found 15 potential secrets (grouped & filtered)

Files with potential secrets:

📄 backend/config.py
   • Api Key: 2 instances
     Line 12: sk_t...ABC123
   • Secret Key: 1 instance
     Line 45: secr...xyz9

Summary by Type:
  • Api Key: 5
  • Secret Key: 3
  • Firebase Key: 2
```

#### Hotspots Command
**Before**:
- Just showed risk numbers
- No explanation of what they mean

**After**:
```
┌─ 📊 Risk Score Guide ─────────────────────┐
│ Risk is calculated from 4 factors:        │
│ • Change Frequency (25%)                  │
│ • Recency (30%)                           │
│ • Authors (20%)                           │
│ • Churn (25%)                             │
│                                           │
│ Risk Categories:                          │
│ 🔴 80-100: CRITICAL                       │
│ 🟠 60-80:  HIGH                           │
│ 🟡 40-60:  MEDIUM                         │
│ 🟢 20-40:  LOW                            │
│ ⚪ 0-20:   MINIMAL                         │
└───────────────────────────────────────────┘
```

### 🔧 Technical Changes

#### Security Pattern Updates
- Increased minimum length for secrets (32 chars for API keys)
- More specific database URL patterns
- Added Firebase key detection
- Improved token detection (Bearer, OAuth)
- Better private key patterns

#### Display Improvements
- Group findings by file
- Show type summaries
- Limit spam (max 2 per type per file)
- Better file path display
- Emoji indicators for risk levels

---

## v2.1.0 - Bug Fixes (2025-02-08)

### 🐛 Fixes
- Security scanner NoneType crash
- .env.example properly skipped
- Churn shows all data when period empty
- Changes command shows files
- .env auto-added to .gitignore

### 📚 Documentation
- Added complete USER_MANUAL.md (20+ pages)
- All commands documented
- Examples and troubleshooting

---

## v2.0.0 - Enhanced Security & Filtering (2025-02-08)

### 🎉 New Features
- Security scanner
- Pre-commit checks
- Filtered analysis
- Change viewer
- Auto .gitignore updates
- Smart file exclusions

---

## v1.0.0 - Initial Release (2025-02-07)

### 🎉 Features
- Hotspot detection
- Churn analysis
- Risk scoring
- SQLite storage
- Rich CLI interface

---

**Current Version**: 2.2.0
**Release Date**: February 8, 2025
**Platform**: macOS
**License**: MIT
