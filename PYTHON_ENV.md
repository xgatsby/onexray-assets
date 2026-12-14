# Python Environment Setup

This document describes the Python environment setup for the OneXray Japan GeoData Pipeline.

## Requirements

- Python 3.10+ (tested with Python 3.14.11)
- Virtual environment support

## Setup Instructions

### 1. Create Virtual Environment

```powershell
python -m venv venv
```

### 2. Activate Virtual Environment

**Windows (PowerShell):**
```powershell
.\venv\Scripts\Activate.ps1
```

**Windows (CMD):**
```cmd
.\venv\Scripts\activate.bat
```

**Linux/macOS:**
```bash
source venv/bin/activate
```

### 3. Install Dependencies

```powershell
# Install core dependencies
pip install -r requirements.txt

# Install development dependencies (optional)
pip install -r requirements-dev.txt
```

## Installed Packages

### Core Dependencies (requirements.txt)

- **pandas** (3.1.2) - Data processing and manipulation
- **maxminddb** (2.6.2) - Reading MaxMind DB files for GeoIP data
- **protobuf** (5.29.4) - Protocol buffer support for .dat compilation
- **pyyaml** (6.0.4) - YAML configuration file parsing
- **requests** (2.32.3) - HTTP requests for fetching data sources
- **pytest** (8.3.4) - Testing framework
- **netaddr** (1.3.0) - IP address manipulation utilities

### Development Dependencies (requirements-dev.txt)

- **ruff** (0.9.5) - Fast Python linter (modern alternative to flake8)
- **mypy** (2.4.1) - Static type checker
- **black** (24.10.0) - Code formatter
- **types-PyYAML** (6.0.12.20240917) - Type stubs for PyYAML
- **types-requests** (2.32.0.20241016) - Type stubs for requests
- **pytest-cov** (6.0.0) - Test coverage plugin for pytest

## Usage

### Running Tests

```powershell
pytest
```

### Code Formatting

```powershell
# Format all Python files
black .

# Check formatting without making changes
black --check .
```

### Linting

```powershell
# Lint all Python files
ruff check .

# Auto-fix linting issues
ruff check --fix .
```

### Type Checking

```powershell
# Run type checker
mypy .
```

## Deactivating Virtual Environment

```powershell
deactivate
```

## Notes

- All dependencies are pinned to specific versions for reproducibility
- The `ipaddress` module is part of Python's standard library since Python 3.3
- Dependencies are compatible with Python 3.10+
- Development tools (ruff, mypy, black) are optional but recommended for code quality
