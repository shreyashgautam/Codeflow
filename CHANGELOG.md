# CodeFlow Changelog

## v2.0.0 - Enhanced Security & Filtering (2025-02-08)

### 🎉 New Features

#### 1. Security Scanner (`codeflow security`)
- **Detects secrets in code**: API keys, passwords, tokens, AWS credentials
- **Pattern matching**: OpenAI keys, Stripe keys, JWT tokens, private keys
- **Masked output**: Shows secrets as `sk_t...ABC123` for safety
- **Smart exclusions**: Auto-skips `.env.example`, `test_*.py`, `mock_*.js`
- **Recommendations**: Guides users to use .env files properly

#### 2. Pre-Commit Safety Check (`codeflow precommit`)
- **Automated validation**: Run before git commit
- **Multi-check system**: Secrets + high-risk files + .env compliance
- **Exit codes**: Returns non-zero if issues found (CI/CD friendly)
- **Git hook ready**: Easy integration with git hooks

#### 3. Detailed Change Viewer (`codeflow changes <file>`)
- **File-specific history**: See all changes for a single file
- **Chunk-level details**: Additions/deletions per commit
- **Author tracking**: Know who changed what when
- **Configurable limit**: Control how many changes to show

#### 4. Filtered Analysis (`codeflow filter <path>`)
- **Path-based filtering**: Analyze `src/`, `backend/`, specific folders
- **Risk summaries**: See risk distribution for filtered area
- **Clean output**: Only relevant files shown
- **Focus feature**: Perfect for large codebases

### ✅ Improvements

#### Auto .gitignore Updates
- **Automatic entry**: Adds `.codeflow/` to `.gitignore` on init
- **No duplicates**: Checks if entry already exists
- **Creates if missing**: Makes new `.gitignore` if needed

#### Smart File Exclusion
- **Package managers**: Excludes `package-lock.json`, `yarn.lock`, `composer.lock`
- **Build artifacts**: Skips `dist/`, `build/`, `node_modules/`
- **Minified files**: Ignores `*.min.js`, `*.min.css`
- **Database files**: Excludes `.codeflow.db` itself

#### Enhanced UI
- **Color-coded panels**: Red for critical, green for safe
- **Better tables**: Improved formatting and alignment
- **Progress indicators**: Clear status during scans
- **Helpful messages**: More context in error messages

### 🔧 Technical Changes

#### New Modules
- `utils/security.py`: SecurityScanner class with regex patterns
- `analysis/changes.py`: ChangeAnalyzer for file history
- Enhanced `git_parser/parser.py`: Better file filtering

#### Updated Commands
- `init_command()`: Now updates .gitignore and filters files
- `hotspots_command()`: Benefits from file filtering
- All commands: Better error handling

#### Dependencies
- No new dependencies added (still just 4)
- Compatible with Python 3.11+
- macOS optimized

### 📚 Documentation

#### New Docs
- Enhanced README.md with security section
- Updated QUICKSTART.md with new commands
- Security best practices guide

#### Updated Docs
- All examples include v2.0 features
- Complete command reference
- Migration guide from v1.0

### 🐛 Bug Fixes
- Fixed: Package-lock.json appearing in hotspots
- Fixed: .codeflow.db showing in analysis
- Improved: File path handling for renames
- Enhanced: Error messages for missing repositories

### 🔒 Security
- **Privacy preserved**: All scanning is local
- **No data upload**: 100% offline operation
- **Masked secrets**: Never shows full values
- **Safe defaults**: Excludes test and example files

---

## v1.0.0 - Initial Release (2025-02-07)

### 🎉 Features

#### Core Commands
1. **`codeflow init`**: Initialize repository analysis
   - SQLite database creation
   - Commit history extraction
   - Metrics computation
   - Risk score calculation

2. **`codeflow hotspots`**: Identify risky files
   - Combined churn + frequency scoring
   - Top N hotspots display
   - Summary statistics

3. **`codeflow churn`**: Analyze code changes
   - Time-windowed analysis (weeks/months/years)
   - Additions/deletions tracking
   - Trend summaries

4. **`codeflow risk-score <path>`**: Calculate risk
   - 4-factor weighted model
   - Risk categorization (CRITICAL to MINIMAL)
   - Directory-based assessment

#### Metrics
- **Code Churn**: Lines added + deleted
- **Change Frequency**: Commits per file
- **Temporal Risk**: Weighted multi-factor score
- **Technical Debt Proxy**: Refactoring indicators

#### Architecture
- Clean 6-layer design
- SQLite with optimized indexes
- Git CLI integration
- Rich terminal UI

### 📊 Database
- 4 main tables (repositories, commits, file_changes, file_metrics)
- 7 performance indexes
- Bulk insert operations
- Transaction support

### 🎨 UI
- Rich library integration
- Color-coded risk levels
- ASCII tables with borders
- Progress spinners

### 📦 Package
- Complete source code (~3,500 lines)
- 13 modules across 6 layers
- Comprehensive documentation
- Installation scripts

---

## Version Comparison

| Feature | v1.0 | v2.0 |
|---------|------|------|
| Hotspot Detection | ✅ | ✅ |
| Churn Analysis | ✅ | ✅ |
| Risk Scoring | ✅ | ✅ |
| Security Scanner | ❌ | ✅ |
| Pre-Commit Check | ❌ | ✅ |
| Change Viewer | ❌ | ✅ |
| Filtered Analysis | ❌ | ✅ |
| Auto .gitignore | ❌ | ✅ |
| Smart Exclusions | ❌ | ✅ |
| Total Commands | 4 | 8 |
| Lines of Code | ~3,500 | ~4,000 |

---

## Upgrade Path

### From v1.0 to v2.0

```bash
# 1. Uninstall v1.0
pip3 uninstall codeflow

# 2. Install v2.0
cd codeflow-v2.0
pip3 install -e .

# 3. Verify version
codeflow --version  # Should show 2.0.0

# 4. Use new features
codeflow security
codeflow precommit
```

**Note**: Existing `.codeflow/` databases are fully compatible!

---

## Future Roadmap

### Planned for v2.1
- [ ] Linux support
- [ ] Windows support
- [ ] Export to JSON/CSV
- [ ] Custom security patterns

### Planned for v3.0
- [ ] Real-time monitoring
- [ ] ASCII charts for trends
- [ ] CI/CD integration
- [ ] Multi-repository analysis

---

**Current Version**: 2.0.0  
**Release Date**: February 8, 2025  
**Platform**: macOS  
**License**: MIT
