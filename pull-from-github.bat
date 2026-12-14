@echo off
REM Script to pull latest changes from GitHub
REM Repository: xgatsby/onexray-assets

echo ============================================
echo Pull from GitHub - xgatsby/onexray-assets
echo ============================================
echo.

cd /d "d:\GeoIP&GeoSites_db\onexray-assets"

REM Check if git repository exists
if not exist .git (
    echo ❌ Error: Not a git repository
    echo Run push-to-github.bat first to initialize
    pause
    exit /b 1
)

REM Check remote
echo Checking remote configuration...
git remote -v

echo.
echo Current branch:
git branch --show-current

echo.
echo Current status:
git status

echo.
echo ============================================
echo Fetching latest changes from GitHub...
echo ============================================
echo.

REM Fetch from remote
git fetch origin

if %errorlevel% neq 0 (
    echo ❌ Fetch failed
    echo.
    echo Possible reasons:
    echo 1. Not connected to internet
    echo 2. Authentication required
    echo 3. Remote repository not set
    echo.
    pause
    exit /b 1
)

echo ✅ Fetch successful
echo.

REM Show what would be pulled
echo Changes that would be pulled:
git log HEAD..origin/main --oneline

echo.
echo ============================================
echo Pulling changes...
echo ============================================
echo.

REM Pull from remote
git pull origin main

if %errorlevel% equ 0 (
    echo.
    echo ============================================
    echo ✅ Successfully pulled from GitHub!
    echo ============================================
    echo.
    echo Repository: https://github.com/xgatsby/onexray-assets
    echo Branch: main
    echo.
    echo Updated files:
    git diff --name-only HEAD@{1} HEAD
    echo.
) else (
    echo.
    echo ============================================
    echo ❌ Pull failed
    echo ============================================
    echo.
    echo Common issues:
    echo.
    echo 1. Local changes conflict with remote
    echo    Solution: Commit or stash local changes first
    echo    - Stash: git stash
    echo    - Commit: git add . ^&^& git commit -m "Local changes"
    echo.
    echo 2. Merge conflict
    echo    Solution: Resolve conflicts manually
    echo    - Open conflicted files
    echo    - Resolve conflicts
    echo    - git add ^<files^>
    echo    - git commit
    echo.
    echo 3. Diverged branches
    echo    Solution: Merge or rebase
    echo    - Merge: git pull --no-rebase
    echo    - Rebase: git pull --rebase
    echo.
)

echo.
pause
