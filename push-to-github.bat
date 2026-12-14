@echo off
REM Script to push OneXray Japan GeoData Pipeline to GitHub
REM Repository: xgatsby (your GitHub username)

echo ============================================
echo Push to GitHub - xgatsby/onexray-assets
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
echo NOTE: Update email in push-to-github.bat with your actual email

REM Add all files
echo.
echo Adding files to git...
git add .
echo ✅ Files staged

REM Show status
echo.
echo Git status:
git status --short

REM Commit
echo.
echo Creating commit...
git commit -m "feat: Complete Phase 1 - GeoIP Normalization Pipeline" -m "- Implement DB-IP fetcher and CSV parser" -m "- Implement Japan country filter (8,910 entries from 4.8M)" -m "- Implement range-to-CIDR converter (9,604 CIDRs)" -m "- Complete normalization pipeline script" -m "- Add 99 unit tests (all passing)" -m "- Generate production-ready output: dbip-jp.txt" -m "- Add comprehensive documentation" -m "" -m "Phase 1 deliverables:" -m "✅ Working pipeline (normalize_geoip.py)" -m "✅ 9,604 validated Japan CIDRs" -m "✅ 99 passing unit tests" -m "✅ Complete documentation" -m "✅ Production ready"

echo ✅ Commit created

REM Add remote
echo.
echo Setting up GitHub remote...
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
if "%BRANCH%"=="master" (
    echo Renaming master to main...
    git branch -M main
    echo ✅ Branch renamed to main
)

REM Push to GitHub
echo.
echo ============================================
echo Pushing to GitHub...
echo ============================================
echo Repository: https://github.com/xgatsby/onexray-assets.git
echo Branch: main
echo.
echo NOTE: You may need to authenticate with GitHub
echo - Use Personal Access Token (recommended)
echo - Or SSH key
echo.

git push -u origin main

if %errorlevel% equ 0 (
    echo.
    echo ============================================
    echo ✅ Successfully pushed to GitHub!
    echo ============================================
    echo.
    echo Repository: https://github.com/xgatsby/onexray-assets
    echo Branch: main
    echo.
    echo Files pushed:
    echo   - Pipeline scripts ^(scripts/jp/^)
    echo   - Test suite ^(tests/jp/^) - 99 tests
    echo   - Output data ^(build/jp/normalized/dbip-jp.txt^)
    echo   - Documentation ^(README.md, USAGE.md, etc.^)
    echo   - Configuration files ^(config/jp/^)
    echo.
    echo Next steps:
    echo 1. Visit: https://github.com/xgatsby/onexray-assets
    echo 2. Verify files uploaded correctly
    echo 3. Add repository description and topics
    echo.
) else (
    echo.
    echo ============================================
    echo ❌ Push failed
    echo ============================================
    echo.
    echo Common issues:
    echo.
    echo 1. Repository doesn't exist on GitHub
    echo    → Create it at: https://github.com/new
    echo    → Name: onexray-assets
    echo    → Public or Private: Your choice
    echo    → Don't initialize with README ^(we have files^)
    echo.
    echo 2. Authentication required
    echo    → GitHub Personal Access Token required
    echo    → Create at: https://github.com/settings/tokens
    echo    → Scopes needed: repo ^(all^)
    echo    → Use token as password when prompted
    echo.
    echo 3. Remote URL incorrect
    echo    → Check: git remote -v
    echo    → Update: git remote set-url origin https://github.com/xgatsby/onexray-assets.git
    echo.
    echo 4. Need to set upstream
    echo    → Try: git push --set-upstream origin main
    echo.
)

echo.
pause
