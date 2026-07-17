#!/usr/bin/env bash
set -eo pipefail

echo "=== [Harness] Initializing Environment Validation ==="

# 1. Virtual Environment
if [ ! -d ".venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv .venv
fi
source .venv/bin/activate

# 2. Dependency Installation
echo "Installing dependencies..."
pip install -q -r requirements.txt

# 3. Code Quality Check
echo "Running Linter..."
if ! black --check app/ tests/; then
    echo "=== [Harness] WARNING: Code style issues detected ==="
    echo "Run 'black app/ tests/' to auto-fix."
fi

# 4. Compilation & Import Guardrail (Pillar 2)
echo "Running Compilation & Import Guardrail..."
if ! python -m py_compile app/*.py; then
    echo "=== [Harness] CRITICAL ERROR: Syntax or compilation errors detected! ==="
    exit 1
fi

if ! python -c "import app.main" 2>&1; then
    echo "=== [Harness] CRITICAL ERROR: Circular import or initialization error in app.main! ==="
    exit 1
fi

# 5. Test Suite Baseline
echo "Running Test Suite..."
if pytest; then
    echo "=== [Harness] SUCCESS: Environment is healthy ==="
    exit 0
else
    echo "=== [Harness] CRITICAL ERROR: Tests are failing ==="
    exit 1
fi
