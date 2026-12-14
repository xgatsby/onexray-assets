# Instructions: Push to GitHub (xgatsby)

## Prerequisites

### 1. Create GitHub Repository (if not exists)

1. Go to: https://github.com/new
2. Repository name: `onexray-assets`
3. Description: `Automated pipeline for generating Japan GeoIP data for Xray/V2Ray clients`
4. Visibility: **Public** (recommended) or Private
5. **DON'T** initialize with README, .gitignore, or license (we have them)
6. Click **Create repository**

### 2. GitHub Authentication

You'll need a **Personal Access Token** (classic):

1. Go to: https://github.com/settings/tokens
2. Click **Generate new token (classic)**
3. Note: `onexray-assets push`
4. Expiration: 90 days (or your preference)
5. Scopes: Check **repo** (all sub-items)
6. Click **Generate token**
7. **Copy the token** (you won't see it again!)

## Method 1: Run the Batch Script (Easiest)

```batch
cd d:\GeoIP&GeoSites_db\onexray-assets
push-to-github.bat
```

**What it does:**
1. Initialize git (if needed)
2. Configure git user
3. Stage all files
4. Create commit with descriptive message
5. Add GitHub remote
6. Push to main branch

**When prompted for password:** Use your **Personal Access Token** (not your GitHub password)

## Method 2: Manual Git Commands

### Step 1: Update email in script

Edit `push-to-github.bat` and replace:
```batch
git config user.email "your-email@example.com"
```

With your actual email:
```batch
git config user.email "your-actual-email@example.com"
```

### Step 2: Run commands manually

```bash
cd d:\GeoIP&GeoSites_db\onexray-assets

# Initialize git
git init

# Configure git
git config user.name "xgatsby"
git config user.email "your-email@example.com"

# Add all files
git add .

# Check status
git status

# Commit
git commit -m "feat: Complete Phase 1 - GeoIP Normalization Pipeline"

# Add remote
git remote add origin https://github.com/xgatsby/onexray-assets.git

# Rename branch to main
git branch -M main

# Push
git push -u origin main
```

## Method 3: Using GitHub Desktop

1. Download GitHub Desktop: https://desktop.github.com/
2. Open GitHub Desktop
3. File → Add Local Repository
4. Choose: `d:\GeoIP&GeoSites_db\onexray-assets`
5. Click "Create Repository"
6. Commit all files with message: "feat: Complete Phase 1 - GeoIP Normalization Pipeline"
7. Click "Publish repository"
8. Choose: `xgatsby/onexray-assets`
9. Click "Publish repository"

## What Gets Pushed

### Files (~16 files + tests)

**Scripts:**
- `scripts/jp/normalize_geoip.py` ✅
- `scripts/jp/fetch_geoip.py` ✅
- `scripts/jp/cidr_converter.py` ✅
- `scripts/jp/validators.py` ✅

**Tests:**
- `tests/jp/test_*.py` (4 test files, 99 tests) ✅

**Output:**
- `build/jp/normalized/dbip-jp.txt` (9,604 CIDRs) ✅

**Documentation:**
- `README.md` ✅
- `USAGE.md` ✅
- `PROJECT_STATUS.md` ✅
- `COMPLETION_REPORT.md` ✅

**Configuration:**
- `config/jp/sources.yml` ✅
- `config/jp/policy.yml` ✅
- `config/jp/categories.yml` ✅

**Other:**
- `.gitignore` ✅
- `requirements.txt` ✅
- `requirements-dev.txt` ✅

### What's Excluded (.gitignore)

**Large files:**
- `*.mmdb` (databases too large for git)
- `*.csv.gz` (compressed CSVs)
- Raw data files

**Python artifacts:**
- `__pycache__/`
- `*.pyc`
- `.venv/`

**Temporary files:**
- `*.log`
- `tmp/`

## After Pushing

### Verify on GitHub

1. Visit: https://github.com/xgatsby/onexray-assets
2. Check files are there:
   - Should see README.md rendered
   - Should see folder structure
   - Should see commit message

### Add Repository Details

1. Click ⚙️ **Settings**
2. Add description: `Automated pipeline for Japan GeoIP data for Xray/V2Ray`
3. Add website: (if you have one)
4. Add topics:
   - `geoip`
   - `xray`
   - `v2ray`
   - `japan`
   - `proxy`
   - `cidr`
   - `python`

### Create Release (Optional)

1. Go to **Releases** tab
2. Click **Create a new release**
3. Tag: `v1.0.0`
4. Release title: `Phase 1: GeoIP Normalization Pipeline`
5. Description:
   ```
   First stable release of the Japan GeoIP pipeline.
   
   Features:
   - ✅ DB-IP database processing
   - ✅ Japan IP filtering (8,910 entries from 4.8M)
   - ✅ CIDR normalization (9,604 blocks)
   - ✅ 99 unit tests (all passing)
   - ✅ Production-ready output
   
   Usage:
   See USAGE.md for detailed instructions.
   ```
6. Attach file: `build/jp/normalized/dbip-jp.txt` (optional)
7. Click **Publish release**

## Troubleshooting

### "Repository not found"

**Solution:** Create repository first on GitHub:
- https://github.com/new
- Name: `onexray-assets`

### "Authentication failed"

**Solution:** Use Personal Access Token as password:
1. Create token: https://github.com/settings/tokens
2. Use token (not GitHub password) when prompted

### "Remote origin already exists"

**Solution:** Update remote URL:
```bash
git remote set-url origin https://github.com/xgatsby/onexray-assets.git
```

### "Failed to push some refs"

**Solution:** Force push (first time only):
```bash
git push -u origin main --force
```

### "Large files warning"

**Solution:** Files >50MB will warn, >100MB will reject:
- Check: `git ls-files -z | xargs -0 du -h | sort -h | tail -20`
- Our files should be <10MB total (safe)

## Alternative: Use SSH Instead of HTTPS

### Setup SSH

```bash
# Generate SSH key
ssh-keygen -t ed25519 -C "your-email@example.com"

# Add to SSH agent
ssh-add ~/.ssh/id_ed25519

# Copy public key
cat ~/.ssh/id_ed25519.pub
```

### Add to GitHub

1. Go to: https://github.com/settings/keys
2. Click **New SSH key**
3. Paste public key
4. Click **Add SSH key**

### Change remote to SSH

```bash
git remote set-url origin git@github.com:xgatsby/onexray-assets.git
git push -u origin main
```

## Verification

After successful push:

```bash
# Verify remote
git remote -v
# Should show:
# origin  https://github.com/xgatsby/onexray-assets.git (fetch)
# origin  https://github.com/xgatsby/onexray-assets.git (push)

# Verify branch
git branch -a
# Should show:
# * main
#   remotes/origin/main
```

## Success!

If everything worked:
- ✅ Repository created on GitHub
- ✅ All files pushed
- ✅ README.md visible on repository page
- ✅ Commit history shows your commit

**Repository URL:** https://github.com/xgatsby/onexray-assets

Share this link with others! 🎉
