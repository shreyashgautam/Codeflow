# CodeFlow Installation Guide (macOS)

## Prerequisites Check

Before installing CodeFlow, verify you have the required tools:

### 1. Check Python Version

```bash
python3 --version
```

**Required**: Python 3.11 or higher

If you need to install/upgrade Python:

```bash
# Using Homebrew
brew install python@3.11

# Verify installation
python3 --version
```

### 2. Check Git

```bash
git --version
```

Git should be pre-installed on macOS. If not:

```bash
brew install git
```

### 3. Check pip

```bash
pip3 --version
```

---

## Installation Steps

### Option 1: Quick Install (Recommended)

```bash
# 1. Navigate to the codeflow directory
cd /path/to/codeflow

# 2. Install CodeFlow
pip3 install -e .

# 3. Verify installation
codeflow --version
```

**Expected Output**: `codeflow, version 1.0.0`

---

### Option 2: Virtual Environment (Isolated Install)

Recommended for avoiding dependency conflicts:

```bash
# 1. Navigate to the codeflow directory
cd /path/to/codeflow

# 2. Create virtual environment
python3 -m venv venv

# 3. Activate virtual environment
source venv/bin/activate

# 4. Install CodeFlow
pip install -e .

# 5. Verify installation
codeflow --version
```

**Note**: You'll need to activate the virtual environment each time:
```bash
source /path/to/codeflow/venv/bin/activate
```

---

### Option 3: Global System Install

```bash
# 1. Navigate to the codeflow directory
cd /path/to/codeflow

# 2. Install globally (may require sudo)
sudo pip3 install -e .

# 3. Verify installation
codeflow --version
```

---

## Post-Installation Verification

### Test Basic Commands

```bash
# Show help
codeflow --help

# Show version
codeflow --version
```

**Expected Help Output**:
```
Usage: codeflow [OPTIONS] COMMAND [ARGS]...

  CodeFlow - Software Evolution Intelligence Tool

Commands:
  churn       Analyze code churn over a time period.
  hotspots    Identify and display hotspot files.
  init        Initialize CodeFlow for a Git repository.
  risk-score  Calculate risk scores for files in a directory.
```

---

## First Usage

### Initialize on a Test Repository

```bash
# Navigate to any Git repository
cd ~/projects/your-git-repo

# Initialize CodeFlow
codeflow init

# View hotspots
codeflow hotspots
```

---

## Troubleshooting Installation

### Error: "command not found: codeflow"

**Solution 1**: Ensure pip install location is in PATH

```bash
# Check where pip installs packages
pip3 show codeflow

# Add to PATH (add to ~/.zshrc or ~/.bash_profile)
export PATH="$PATH:$HOME/Library/Python/3.11/bin"

# Reload shell
source ~/.zshrc  # or source ~/.bash_profile
```

**Solution 2**: Use python -m to run directly

```bash
python3 -m codeflow --help
```

**Solution 3**: Reinstall with --user flag

```bash
pip3 install --user -e .
```

---

### Error: "ModuleNotFoundError: No module named 'click'"

**Solution**: Dependencies not installed properly

```bash
# Reinstall with dependencies
cd /path/to/codeflow
pip3 install -e .

# Or install dependencies manually
pip3 install -r requirements.txt
```

---

### Error: "Permission denied"

**Solution 1**: Install in user directory

```bash
pip3 install --user -e .
```

**Solution 2**: Use virtual environment (see Option 2)

**Solution 3**: Use sudo (not recommended)

```bash
sudo pip3 install -e .
```

---

### Error: "python3: command not found"

**Solution**: Install Python 3.11+

```bash
# Using Homebrew
brew install python@3.11

# Verify
python3 --version
```

---

## Uninstallation

### Remove CodeFlow

```bash
pip3 uninstall codeflow
```

### Remove All Data

```bash
# Navigate to repository
cd ~/projects/your-repo

# Remove CodeFlow database
rm -rf .codeflow/
```

---

## Updating CodeFlow

If you receive an updated version:

```bash
# Navigate to new codeflow directory
cd /path/to/new-codeflow

# Uninstall old version
pip3 uninstall codeflow

# Install new version
pip3 install -e .

# Verify version
codeflow --version
```

**Note**: Your existing `.codeflow/` databases in repositories are compatible.

---

## Shell Integration (Optional)

### Add to PATH Permanently

Add to `~/.zshrc` (for zsh) or `~/.bash_profile` (for bash):

```bash
# CodeFlow
export PATH="$PATH:$HOME/Library/Python/3.11/bin"
```

Reload:

```bash
source ~/.zshrc
```

### Create Alias (Optional)

```bash
# Add to ~/.zshrc or ~/.bash_profile
alias cf='codeflow'

# Now you can use
cf init
cf hotspots
```

---

## Verification Checklist

Before using CodeFlow on your repositories:

- [ ] `python3 --version` shows 3.11 or higher
- [ ] `git --version` shows Git is installed
- [ ] `pip3 --version` shows pip is available
- [ ] `codeflow --version` shows version 1.0.0
- [ ] `codeflow --help` displays all commands
- [ ] Test `codeflow init` on a sample repository

---

## Getting Help

### Command Help

```bash
# General help
codeflow --help

# Command-specific help
codeflow init --help
codeflow hotspots --help
codeflow churn --help
codeflow risk-score --help
```

### Common Commands Quick Reference

```bash
# Initialize repository
codeflow init

# Find hotspots
codeflow hotspots

# Analyze churn (last 3 months)
codeflow churn --last 3m

# Calculate risk for directory
codeflow risk-score src/
```

---

## Next Steps

After successful installation:

1. Read the [README.md](README.md) for full documentation
2. Test on a sample Git repository
3. Explore different commands and options
4. Integrate into your development workflow

---

## Support

If you encounter issues not covered here:

1. Check the Troubleshooting section
2. Verify all prerequisites
3. Try reinstalling in a virtual environment
4. Review the README.md for usage examples

---

**Installation complete! You're ready to analyze your codebase evolution.**
