#!/usr/bin/env bash
# ¥$BÖT — Quick setup script
# Usage: bash setup.sh

set -e

echo ""
echo "╔══════════════════════════════════════════════════════════╗"
echo "║          ¥ \$ B Ö T  —  Setup Script                     ║"
echo "║        Intent-Based Conversational Userbot v2.0          ║"
echo "╚══════════════════════════════════════════════════════════╝"
echo ""

# ── Check Python version ──────────────────────────────────────────────────────

PYTHON=""
for cmd in python3.12 python3.11 python3 python; do
    if command -v "$cmd" &>/dev/null; then
        version=$("$cmd" -c 'import sys; print(sys.version_info >= (3, 11))')
        if [ "$version" = "True" ]; then
            PYTHON="$cmd"
            break
        fi
    fi
done

if [ -z "$PYTHON" ]; then
    echo "✗  Python 3.11+ is required but was not found."
    echo "   Install it from https://python.org or via your package manager."
    exit 1
fi

echo "✓  Found Python: $($PYTHON --version)"

# ── Create virtual environment ────────────────────────────────────────────────

if [ ! -d "venv" ]; then
    echo "…  Creating virtual environment..."
    $PYTHON -m venv venv
    echo "✓  Virtual environment created"
else
    echo "✓  Virtual environment already exists"
fi

# ── Activate and install dependencies ────────────────────────────────────────

source venv/bin/activate 2>/dev/null || . venv/bin/activate

echo "…  Installing dependencies..."
pip install --quiet --upgrade pip
pip install --quiet -r requirements.txt
echo "✓  Dependencies installed"

# ── Check for ffmpeg (needed for voice) ──────────────────────────────────────

if command -v ffmpeg &>/dev/null; then
    echo "✓  ffmpeg found"
else
    echo "⚠  ffmpeg not found — voice commands may not work"
    echo "   Install: sudo apt install ffmpeg -y  (Debian/Ubuntu)"
    echo "            pkg install ffmpeg -y        (Termux)"
fi

# ── Copy .env.example ─────────────────────────────────────────────────────────

if [ ! -f ".env" ] && [ -f ".env.example" ]; then
    cp .env.example .env
    echo "✓  Created .env from .env.example"
fi

# ── Done ──────────────────────────────────────────────────────────────────────

echo ""
echo "╔══════════════════════════════════════════════════════════╗"
echo "║  ✓  Setup complete!                                      ║"
echo "╚══════════════════════════════════════════════════════════╝"
echo ""
echo "  Next steps:"
echo "  1.  Edit main.py and set API_ID, API_HASH, OWNER_ID"
echo "  2.  (Optional) Set GROQ_API_KEY in .env for AI features"
echo "  3.  Run:  source venv/bin/activate && python main.py"
echo ""
echo "  First run will ask for your phone number and login code."
echo "  After that, it starts instantly every time."
echo ""
