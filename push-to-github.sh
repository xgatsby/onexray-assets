#!/bin/bash
# Script to push OneXray Japan GeoData Pipeline to GitHub
# Repository: xgatsby (your GitHub username)

echo "============================================"
echo "Push to GitHub - xgatsby/onexray-assets"
echo "============================================"
echo ""

# Navigate to repository
cd "d:/GeoIP&GeoSites_db/onexray-assets"

# Check if git is initialized
if [ ! -d .git ]; then
    echo "Initializing git repository..."
    git init
    echo "✅ Git initialized"
else
    echo "✅ Git repository exists"
fi

# Configure git (if needed)
echo ""
echo "Configuring git user..."
git config user.name "xgatsby"
git config user.email "your-email@example.com"  # Update this with your email
echo "✅ Git configured"

# Add all files
echo ""
echo "Adding files to git..."
git add .
echo "✅ Files staged"

# Show status
echo ""
echo "Git status:"
git status --short

# Commit
echo ""
echo "Creating commit..."
git commit -m "feat: Complete Phase 1 - GeoIP Normalization Pipeline

- Implement DB-IP fetcher and CSV parser
- Implement Japan country filter (8,910 entries from 4.8M)
- Implement range-to-CIDR converter (9,604 CIDRs)
- Complete normalization pipeline script
- Add 99 unit tests (all passing)
- Generate production-ready output: dbip-jp.txt
- Add comprehensive documentation (README, USAGE, PROJECT_STATUS)

Phase 1 deliverables:
✅ Working pipeline script (normalize_geoip.py)
✅ 9,604 validated Japan CIDR blocks
✅ 99 passing unit tests
✅ Complete documentation
✅ Production ready

Phase 2-4 deferred (automation not required for basic use)."

echo "✅ Commit created"

# Add remote (if not exists)
echo ""
echo "Setting up GitHub remote..."
if ! git remote | grep -q origin; then
    echo "Adding remote origin..."
    git remote add origin https://github.com/xgatsby/onexray-assets.git
    echo "✅ Remote added"
else
    echo "Remote origin already exists"
    git remote -v
fi

# Create main branch if on master
BRANCH=$(git branch --show-current)
if [ "$BRANCH" = "master" ]; then
    echo ""
    echo "Renaming master to main..."
    git branch -M main
    echo "✅ Branch renamed to main"
fi

# Push to GitHub
echo ""
echo "Pushing to GitHub..."
echo "Repository: https://github.com/xgatsby/onexray-assets.git"
echo "Branch: main"
echo ""

git push -u origin main

if [ $? -eq 0 ]; then
    echo ""
    echo "============================================"
    echo "✅ Successfully pushed to GitHub!"
    echo "============================================"
    echo ""
    echo "Repository: https://github.com/xgatsby/onexray-assets"
    echo "Branch: main"
    echo ""
    echo "Files pushed:"
    echo "  - Pipeline scripts (scripts/jp/)"
    echo "  - Test suite (tests/jp/) - 99 tests"
    echo "  - Output data (build/jp/normalized/dbip-jp.txt)"
    echo "  - Documentation (README.md, USAGE.md, etc.)"
    echo "  - Configuration files (config/jp/)"
    echo ""
else
    echo ""
    echo "============================================"
    echo "❌ Push failed"
    echo "============================================"
    echo ""
    echo "Common issues:"
    echo "1. Repository doesn't exist on GitHub"
    echo "   → Create it at: https://github.com/new"
    echo "   → Name: onexray-assets"
    echo ""
    echo "2. Authentication required"
    echo "   → Use GitHub Personal Access Token"
    echo "   → Or configure SSH keys"
    echo ""
    echo "3. Remote URL incorrect"
    echo "   → Check: git remote -v"
    echo "   → Update: git remote set-url origin <correct-url>"
    echo ""
fi
