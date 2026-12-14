@echo off
REM Script to check git repository status
REM Repository: xgatsby/onexray-assets

echo ============================================
echo Git Status Check - xgatsby/onexray-assets
echo ============================================
echo.

cd /d "d:\GeoIP&GeoSites_db\onexray-assets"

REM Check if git repository exists
if not exist .git (
    echo ❌ Not a git repository
    echo.
    echo To initialize and push to GitHub:
    echo   1. Create repository at: https://github.com/new
    echo   2. Run: push-to-github.bat
    echo.
    pause
    exit /b 1
)

echo ✅ Git repository exists
echo.

REM Show current branch
echo Current Branch:
git branch --show-current
echo.

REM Show remote configuration
echo Remote Configuration:
git remote -v
echo.

REM Show last commit
echo Last Commit:
git log -1 --oneline
echo.

REM Show working directory status
echo Working Directory Status:
git status
echo.

REM Show unpushed commits
echo Unpushed Commits (local vs remote):
git log origin/main..HEAD --oneline 2>nul
if %errorlevel% neq 0 (
    echo (Remote not configured or not fetched yet)
) else (
    if "%errorlevel%"=="0" (
        echo No unpushed commits
    )
)
echo.

REM Show unpulled commits
echo Unpulled Commits (remote vs local):
git log HEAD..origin/main --oneline 2>nul
if %errorlevel% neq 0 (
    echo (Remote not configured or not fetched yet)
    echo Run: git fetch origin
) else (
    if "%errorlevel%"=="0" (
        echo No unpulled commits
    )
)
echo.

REM Show file statistics
echo Repository Statistics:
echo.
echo Total files tracked:
git ls-files | find /c /v ""
echo.
echo Total commits:
git rev-list --count HEAD
echo.
echo Repository size:
git count-objects -vH
echo.

echo ============================================
echo Status Check Complete
echo ============================================
echo.
echo Quick Actions:
echo   - To pull latest:  pull-from-github.bat
echo   - To push changes: push-to-github.bat
echo   - To view remote:  https://github.com/xgatsby/onexray-assets
echo.
pause
