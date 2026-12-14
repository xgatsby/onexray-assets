# Git Commands Guide - Quick Reference

## Scripts Available

### 1. Check Git Status
```batch
check-git-status.bat
```
**Shows:**
- Current branch
- Remote configuration
- Last commit
- Working directory status
- Unpushed/unpulled commits
- Repository statistics

### 2. Pull from GitHub
```batch
pull-from-github.bat
```
**Does:**
- Fetch latest changes from GitHub
- Show what would be updated
- Pull and merge changes
- Handle conflicts if any

### 3. Push to GitHub
```batch
push-to-github.bat
```
**Does:**
- Stage all changes
- Create commit
- Push to GitHub
- Set up remote if needed

---

## Manual Git Commands

### Check Status
```bash
cd d:\GeoIP&GeoSites_db\onexray-assets

# See current status
git status

# See last commits
git log --oneline -5

# See remote
git remote -v

# See current branch
git branch
```

### Pull Changes
```bash
# Fetch from remote (no merge)
git fetch origin

# See what would be pulled
git log HEAD..origin/main --oneline

# Pull and merge
git pull origin main
```

### Push Changes
```bash
# Stage all changes
git add .

# Create commit
git commit -m "Your commit message"

# Push to GitHub
git push origin main
```

### Sync with Remote
```bash
# Full sync
git fetch origin
git status
git pull origin main
```

---

## Common Scenarios

### Scenario 1: Check if Repository is Up to Date

```batch
# Run status check
check-git-status.bat
```

Look for:
- "No unpushed commits" = Your local is synced
- "No unpulled commits" = Remote has no new changes

### Scenario 2: Pull Latest Changes from GitHub

**Someone pushed updates to GitHub, you want to get them:**

```batch
# Option A: Use script
pull-from-github.bat

# Option B: Manual
git pull origin main
```

### Scenario 3: Push Your Local Changes to GitHub

**You made changes locally, want to push to GitHub:**

```batch
# Option A: Use script
push-to-github.bat

# Option B: Manual
git add .
git commit -m "Description of changes"
git push origin main
```

### Scenario 4: Conflicts During Pull

**If pull shows conflicts:**

```bash
# 1. See conflicted files
git status

# 2. Open conflicted files and resolve
# Look for markers:
# <<<<<<< HEAD
# Your changes
# =======
# Remote changes
# >>>>>>> origin/main

# 3. After resolving, stage files
git add <resolved-files>

# 4. Complete merge
git commit -m "Resolved merge conflicts"
```

### Scenario 5: Discard Local Changes

**You want to match GitHub exactly:**

```bash
# WARNING: This deletes local changes!

# Discard all local changes
git reset --hard origin/main

# Or stash them (save for later)
git stash
git pull origin main
# To get stashed changes back:
git stash pop
```

---

## Repository Information

**Local Path:**
```
d:\GeoIP&GeoSites_db\onexray-assets
```

**GitHub Repository:**
```
https://github.com/xgatsby/onexray-assets
```

**Remote URL:**
```
https://github.com/xgatsby/onexray-assets.git
```

**Branch:**
```
main
```

---

## Workflow Examples

### Daily Workflow

```bash
# Morning: Pull latest changes
git pull origin main

# Work on files...
# (edit scripts, update docs, etc.)

# Evening: Push your changes
git add .
git commit -m "Updated pipeline scripts"
git push origin main
```

### Collaboration Workflow

```bash
# Before starting work
git pull origin main

# Make your changes
# (edit files)

# Stage specific files
git add scripts/jp/normalize_geoip.py
git add README.md

# Commit with descriptive message
git commit -m "feat: Add validation for empty CIDR lists"

# Push to GitHub
git push origin main
```

### Feature Branch Workflow

```bash
# Create new branch for feature
git checkout -b feature/add-geolite2

# Work on feature
# (edit files)

# Commit changes
git add .
git commit -m "feat: Add GeoLite2 validator"

# Push feature branch
git push origin feature/add-geolite2

# On GitHub: Create Pull Request
# After PR merged: Switch back to main
git checkout main
git pull origin main
```

---

## Troubleshooting

### "fatal: not a git repository"

**Solution:** Initialize git first
```bash
git init
git remote add origin https://github.com/xgatsby/onexray-assets.git
```

### "Authentication failed"

**Solution:** Use Personal Access Token
1. Create token: https://github.com/settings/tokens
2. Use token as password (not GitHub password)

### "rejected: non-fast-forward"

**Solution:** Someone pushed before you
```bash
# Pull first, then push
git pull origin main
git push origin main
```

### "Your branch is ahead by X commits"

**Solution:** You have unpushed commits
```bash
# Push them
git push origin main
```

### "Your branch is behind by X commits"

**Solution:** Remote has new commits
```bash
# Pull them
git pull origin main
```

---

## Git Configuration

### Set Your Identity

```bash
git config user.name "xgatsby"
git config user.email "your-email@example.com"
```

### View Configuration

```bash
# Local (this repo only)
git config --list --local

# Global (all repos)
git config --list --global
```

---

## Useful Git Commands

### Viewing History

```bash
# Last 10 commits
git log --oneline -10

# With changes
git log -p -2

# Graphical view
git log --graph --oneline --all

# Commits by author
git log --author="xgatsby"
```

### Viewing Changes

```bash
# Changes not yet staged
git diff

# Changes staged for commit
git diff --staged

# Changes between commits
git diff HEAD~1 HEAD

# Changes in specific file
git diff README.md
```

### Undoing Changes

```bash
# Unstage file (keep changes)
git reset HEAD <file>

# Discard changes in file
git checkout -- <file>

# Undo last commit (keep changes)
git reset --soft HEAD~1

# Undo last commit (discard changes)
git reset --hard HEAD~1
```

---

## Quick Reference Card

| Task | Command |
|------|---------|
| Check status | `git status` |
| Pull changes | `git pull origin main` |
| Stage all | `git add .` |
| Commit | `git commit -m "message"` |
| Push | `git push origin main` |
| View log | `git log --oneline -10` |
| Create branch | `git checkout -b branch-name` |
| Switch branch | `git checkout branch-name` |
| Merge branch | `git merge branch-name` |
| Discard changes | `git reset --hard` |

---

## Safety Tips

1. **Always pull before push**
   ```bash
   git pull origin main
   git push origin main
   ```

2. **Commit often with clear messages**
   ```bash
   git commit -m "fix: Resolve CIDR validation bug"
   ```

3. **Don't push sensitive data**
   - Check .gitignore
   - Don't commit passwords, tokens, keys

4. **Use branches for experiments**
   ```bash
   git checkout -b experiment
   # Try things...
   # If works: merge
   # If fails: delete branch
   ```

5. **Backup before destructive operations**
   ```bash
   git stash  # Safe way to discard changes temporarily
   ```

---

## Resources

- **GitHub Repository:** https://github.com/xgatsby/onexray-assets
- **Git Documentation:** https://git-scm.com/doc
- **GitHub Guides:** https://guides.github.com/

---

**Quick Action:**

Run this to check everything:
```batch
check-git-status.bat
```
