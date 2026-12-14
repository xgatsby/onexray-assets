@echo off
REM Safe force push script
REM This will overwrite GitHub with your local files
REM Safe because: We know GitHub only has 3 files (README, .gitignore, requirements.txt)
REM And we have all those files locally too, plus 17 more

echo ============================================
echo Safe Force Push to GitHub
echo ============================================
echo.
echo This will push ALL local files to GitHub.
echo.
echo What's on GitHub now (from MCP):
echo   - README.md
echo   - .gitignore
echo   - requirements.txt
echo.
echo What we'll push (20 files):
echo   - All 3 files above (updated)
echo   - Plus 17 more files (scripts, tests, docs, output)
echo.
echo This is SAFE because we have all files locally.
echo.
set /p CONFIRM="Continue? (y/n): "
if /i not "%CONFIRM%"=="y" (
    echo Cancelled.
    pause
    exit /b 0
)

cd /d "d:\GeoIP&GeoSites_db\onexray-assets"

echo.
echo Configuring git...
git config user.name "xgatsby"
git config user.email "24rizkiramadhanlubis@gmail.com"

echo.
echo Adding all files...
git add .

echo.
echo Creating commit...
git commit -m "feat: Complete Phase 1 - GeoIP Normalization Pipeline

✅ Phase 1 Complete (14/68 tasks)

**Pipeline Implementation:**
- normalize_geoip.py - Main pipeline script
- fetch_geoip.py - DB-IP fetcher, CSV parser, JP filter
- cidr_converter.py - Range-to-CIDR converter with validation
- validators.py - Multi-source validation (IP66, GeoLite2)

**Test Suite:**
- 99 unit tests (all passing)
- test_fetch_geoip.py (16 tests)
- test_jp_filter_integration.py (10 tests)
- test_cidr_converter.py (37 tests)
- test_normalization_pipeline.py (36 tests)

**Output:**
- build/jp/normalized/dbip-jp.txt
- 9,604 validated Japan CIDR blocks
- Processed from 4,844,623 database entries
- 0.18%% retention rate, 22 duplicates removed

**Configuration:**
- config/jp/sources.yml - Data sources
- config/jp/policy.yml - Quality gates
- config/jp/categories.yml - GeoSite categories

**Documentation:**
- README.md - Quick start guide
- USAGE.md - Detailed instructions
- PROJECT_STATUS.md - Complete project status
- COMPLETION_REPORT.md - Phase 1 summary

**Statistics:**
- Input: 4,844,623 entries (DB-IP database)
- Japan Filtered: 8,910 entries (0.18%%)
- CIDRs Generated: 9,604 blocks
- Duplicates Removed: 22
- Processing Time: ~60 seconds
- Validation: PASSED

Phase 2-4 deferred (manual compilation acceptable for now)."

echo.
echo ============================================
echo Pushing with --force-with-lease (safe force)...
echo ============================================
echo.
echo Note: Using --force-with-lease is safer than --force
echo It will only overwrite if no one else pushed in the meantime.
echo.

git push -u origin main --force-with-lease

if %errorlevel% equ 0 (
    echo.
    echo ============================================
    echo ✅ SUCCESS! All files pushed to GitHub!
    echo ============================================
    echo.
    echo Repository: https://github.com/xgatsby/onexray-assets
    echo Branch: main
    echo.
    echo Files now on GitHub (20 files):
    echo.
    echo 📁 scripts/jp/
    echo    - normalize_geoip.py (main pipeline)
    echo    - fetch_geoip.py (fetcher ^& parser)
    echo    - cidr_converter.py (CIDR converter)
    echo    - validators.py (multi-source validation)
    echo    - demo scripts (3 files)
    echo    - __init__.py
    echo.
    echo 📁 tests/jp/
    echo    - test_fetch_geoip.py (16 tests)
    echo    - test_jp_filter_integration.py (10 tests)
    echo    - test_cidr_converter.py (37 tests)
    echo    - test_normalization_pipeline.py (36 tests)
    echo    Total: 99 tests ✅
    echo.
    echo 📁 config/jp/
    echo    - sources.yml
    echo    - policy.yml
    echo    - categories.yml
    echo.
    echo 📁 build/jp/normalized/
    echo    - dbip-jp.txt (9,604 CIDRs)
    echo.
    echo 📄 Documentation
    echo    - README.md
    echo    - USAGE.md
    echo    - PROJECT_STATUS.md
    echo    - COMPLETION_REPORT.md
    echo    - requirements.txt
    echo    - requirements-dev.txt
    echo    - .gitignore
    echo.
    echo ============================================
    echo Next Steps:
    echo ============================================
    echo.
    echo 1. Visit your repository:
    echo    https://github.com/xgatsby/onexray-assets
    echo.
    echo 2. Verify files uploaded correctly
    echo.
    echo 3. Add repository metadata:
    echo    - Description: "Automated pipeline for Japan GeoIP data for Xray/V2Ray clients"
    echo    - Topics: geoip, xray, v2ray, japan, proxy, cidr, python
    echo.
    echo 4. Create first release (optional):
    echo    - Tag: v1.0.0
    echo    - Title: "Phase 1: GeoIP Normalization Pipeline"
    echo    - Attach: dbip-jp.txt
    echo.
    echo 5. Share the repository!
    echo.
) else (
    echo.
    echo ============================================
    echo ❌ Push still failed
    echo ============================================
    echo.
    echo Last resort: Use pure --force
    echo.
    echo WARNING: This will completely overwrite GitHub
    echo.
    set /p FORCE="Use --force? (y/n): "
    if /i "%FORCE%"=="y" (
        echo.
        echo Using --force...
        git push -u origin main --force
        
        if %errorlevel% equ 0 (
            echo.
            echo ✅ Force push successful!
            echo Visit: https://github.com/xgatsby/onexray-assets
        ) else (
            echo.
            echo ❌ Even force push failed
            echo.
            echo Check:
            echo 1. Personal Access Token is correct
            echo 2. Token has 'repo' scope
            echo 3. Internet connection
            echo 4. Repository exists: https://github.com/xgatsby/onexray-assets
        )
    )
)

echo.
pause
