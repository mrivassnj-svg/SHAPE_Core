#!/usr/bin/env bash
# =============================================================================
# SHAPE — Build & Verification Script
# Group 3 | ITAI2376-14562
# Members: Cherluk Sumdin · Olubukola Kukoyi · Taki Eddine Boubekri · Michael Rivas
#
# Run from your Kali terminal to prove the full project builds and all tests
# pass from a clean clone — no IDE, no AI assistant, just the repo and Python.
#
# Usage:
#   chmod +x verify_build.sh
#   ./verify_build.sh
#
# What it does:
#   1. Clones the repo into a fresh temp directory
#   2. Creates an isolated Python venv
#   3. Installs all dependencies from requirements.txt
#   4. Runs the full pytest suite
#   5. Prints a pass/fail summary
# =============================================================================

set -euo pipefail

REPO_URL="https://github.com/mrivassnj-svg/SHAPE_Core.git"
WORK_DIR="$(mktemp -d /tmp/SHAPE_verify_XXXXXX)"

GREEN='\033[0;32m'
RED='\033[0;31m'
CYAN='\033[0;36m'
BOLD='\033[1m'
RESET='\033[0m'

banner() {
    echo -e "\n${CYAN}${BOLD}══════════════════════════════════════════════════════════${RESET}"
    echo -e "${CYAN}${BOLD}  $1${RESET}"
    echo -e "${CYAN}${BOLD}══════════════════════════════════════════════════════════${RESET}\n"
}

pass() { echo -e "${GREEN}${BOLD}✔  $1${RESET}"; }
fail() { echo -e "${RED}${BOLD}✘  $1${RESET}"; }

# ---------------------------------------------------------------------------
# Step 1 — Clone
# ---------------------------------------------------------------------------
banner "STEP 1 — Cloning from GitHub"
echo "Repo:    $REPO_URL"
echo "Target:  $WORK_DIR"
git clone "$REPO_URL" "$WORK_DIR/SHAPE_Core"
cd "$WORK_DIR/SHAPE_Core"
pass "Clone complete  (commit: $(git rev-parse --short HEAD))"

# ---------------------------------------------------------------------------
# Step 2 — Python venv
# ---------------------------------------------------------------------------
banner "STEP 2 — Creating isolated Python virtual environment"
python3 -m venv .venv
source .venv/bin/activate
python3 --version
pass "venv created"

# ---------------------------------------------------------------------------
# Step 3 — Install dependencies
# ---------------------------------------------------------------------------
banner "STEP 3 — Installing dependencies (requirements.txt)"
pip install --quiet --upgrade pip
pip install --quiet -r requirements.txt
pass "Dependencies installed"

# ---------------------------------------------------------------------------
# Step 4 — Run tests
# ---------------------------------------------------------------------------
banner "STEP 4 — Running pytest suite"
set +e    # don't exit on test failure — capture and report cleanly
python3 -m pytest tests/ -v --tb=short 2>&1 | tee /tmp/shape_pytest_output.txt
PYTEST_EXIT=$?
set -e

# ---------------------------------------------------------------------------
# Step 5 — Parse and report results
# ---------------------------------------------------------------------------
banner "STEP 5 — Results"

PASSED=$(grep -oP '\d+ passed' /tmp/shape_pytest_output.txt | grep -oP '\d+' | tail -1 || echo 0)
FAILED=$(grep -oP '\d+ failed' /tmp/shape_pytest_output.txt | grep -oP '\d+' | tail -1 || echo 0)
SKIPPED=$(grep -oP '\d+ skipped' /tmp/shape_pytest_output.txt | grep -oP '\d+' | tail -1 || echo 0)

echo "  Passed : $PASSED"
echo "  Failed : $FAILED"
echo "  Skipped: $SKIPPED  (require notebook artefacts — expected)"
echo ""

if [ "$FAILED" -eq 0 ]; then
    pass "ALL TESTS PASS — SHAPE academic build is verified."
    echo ""
    echo -e "  ${BOLD}Project:${RESET}  SHAPE — Self-Healing Autonomous Programming Engine"
    echo -e "  ${BOLD}Course:${RESET}   ITAI2376-14562"
    echo -e "  ${BOLD}Group:${RESET}    Cherluk Sumdin · Olubukola Kukoyi · Taki Eddine Boubekri · Michael Rivas"
    echo -e "  ${BOLD}Commit:${RESET}   $(git rev-parse HEAD)"
    echo -e "  ${BOLD}Built:${RESET}    $(date -u '+%Y-%m-%d %H:%M UTC')"
    EXIT_CODE=0
else
    fail "BUILD FAILED — $FAILED test(s) did not pass."
    EXIT_CODE=1
fi

# ---------------------------------------------------------------------------
# Cleanup
# ---------------------------------------------------------------------------
deactivate 2>/dev/null || true
echo ""
echo "Work dir: $WORK_DIR  (remove manually when done)"
exit $EXIT_CODE
