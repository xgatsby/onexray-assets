@echo off
REM Script to sync with GitHub and push all files
REM This handles the case where remote has commits we don't have locally

echo ============================================
echo Sync and Push to GitHub - xgatsby/onexray-assets
echo ============================================
echo.

cd /d "d:\GeoIP&GeoSites_db\onexray-assets"

REM Check if git is initialized
if not exist .git (
    echo Initializing git repository...
    git init
    echo ✅ Git initialized
) else (
    echo ✅ Git repository exists
)

REM Configure git
echo.
echo Configuring git user...
git config user.name "xgatsby"
git config user.email "24rizkiramadhanlubis@gmail.com"
echo ✅ Git configured
echo.
echo NOTE: Update email in sync-and-push.bat with your actual email

REM Check remote
echo.
echo Checking remote configuration...
git remote | findstr origin >nul
if errorlevel 1 (
    echo Adding remote origin...
    git remote add origin https://github.com/xgatsby/onexray-assets.git
    echo ✅ Remote added
) else (
    echo Remote origin already exists
    git remote -v
)

REM Rename branch to main if needed
echo.
for /f "tokens=*" %%i in ('git branch --show-current') do set BRANCH=%%i
if "%BRANCH%"=="" (
    echo Creating main branch...
    git checkout -b main
)
if "%BRANCH%"=="master" (
    echo Renaming master to main...
    git branch -M main
)

echo.
echo ============================================
echo Step 1: Fetching from GitHub...
echo ============================================
echo.

REM Fetch from remote to see what's there
git fetch origin

if %errorlevel% neq 0 (
    echo ❌ Fetch failed - check authentication
    pause
    exit /b 1
)

echo ✅ Fetch successful
echo.

REM Check if remote main exists
git rev-parse origin/main >nul 2>&1
if %errorlevel% equ 0 (
    echo Remote branch origin/main exists
    echo.
    echo Commits on remote:
    git log origin/main --oneline -5
    echo.
    
    echo ============================================
    echo Step 2: Merging remote changes...
    echo ============================================
    echo.
    echo Strategy: Pull with rebase to integrate remote commits
    echo.
    
    REM Pull with rebase (cleaner history)
    git pull --rebase origin main
    
    if %errorlevel% neq 0 (
        echo.
        echo ⚠️  Merge conflict or rebase issue
        echo.
        echo Trying merge strategy instead...
        git rebase --abort 2>nul
        git pull --no-rebase origin main
        
        if %errorlevel% neq 0 (
            echo.
            echo ❌ Automatic merge failed
            echo.
            echo Manual resolution needed:
            echo 1. Resolve conflicts in files
            echo 2. git add ^<files^>
            echo 3. git commit
            echo 4. Run this script again
            echo.
            pause
            exit /b 1
        )
    )
    
    echo ✅ Remote changes merged
) else (
    echo Remote branch origin/main does not exist yet
    echo Will create it on first push
)

echo.
echo ============================================
echo Step 3: Staging local files...
echo ============================================
echo.

REM Add all files
git add .

echo ✅ Files staged
echo.
echo Status:
git status --short

echo.
echo ============================================
echo Step 4: Committing changes...
echo ============================================
echo.

REM Create commit
git commit -m "feat: Complete Phase 1 - Add pipeline scripts, tests, and documentation

- Add normalize_geoip.py main pipeline script
- Add fetch_geoip.py DB-IP fetcher and parser  
- Add cidr_converter.py range-to-CIDR converter
- Add validators.py for multi-source validation
- Add 99 unit tests (all passing)
- Add PROJECT_STATUS.md and COMPLETION_REPORT.md
- Add configuration files (sources.yml, policy.yml, categories.yml)
- Add output: dbip-jp.txt with 9,604 Japan CIDRs
- Add documentation and helper scripts

Phase 1 implementation complete.
Pipeline processes 4.8M entries, generates 9,604 validated CIDRs."

if %errorlevel% equ 0 (
    echo ✅ Commit created
) else (
    echo No changes to commit or commit failed
)

echo.
echo ============================================
echo Step 5: Pushing to GitHub...
echo ============================================
echo.

REM Push to GitHub
git push -u origin main

if %errorlevel% equ 0 (
    echo.
    echo ============================================
    echo ✅ Successfully synced and pushed to GitHub!
    echo ============================================
    echo.
    echo Repository: https://github.com/xgatsby/onexray-assets
    echo Branch: main
    echo.
    echo All files now on GitHub:
    echo   - Pipeline scripts (scripts/jp/)
    echo   - Test suite (tests/jp/) - 99 tests
    echo   - Output data (build/jp/normalized/dbip-jp.txt)
    echo   - Documentation (README.md, USAGE.md, etc.)
    echo   - Configuration files (config/jp/)
    echo.
    echo Next steps:
    echo 1. Visit: https://github.com/xgatsby/onexray-assets
    echo 2. Verify files uploaded correctly
    echo 3. Add repository description and topics
    echo 4. Consider creating a release (v1.0.0)
    echo.
) else (
    echo.
    echo ============================================
    echo ❌ Push failed
    echo ============================================
    echo.
    echo Possible issues:
    echo 1. Authentication failed
    echo    → Use Personal Access Token as password
    echo.
    echo 2. Network issue
    echo    → Check internet connection
    echo.
    echo 3. Permission issue
    echo    → Verify token has 'repo' scope
    echo.
)

echo.
pause
