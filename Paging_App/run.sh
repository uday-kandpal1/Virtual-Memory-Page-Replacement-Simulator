#!/usr/bin/env bash
# Sets up and runs the Page Replacement Simulator on Ubuntu / Linux.
# Usage:  bash run.sh

set -e

# Always work from the folder this script is in, wherever it is called from
cd "$(dirname "$0")"

# Check that the project files are here
for f in app.py algorithms.py metrics.py visualization.py requirements.txt; do
    if [ ! -f "$f" ]; then
        echo "Error: $f not found in $(pwd)"
        exit 1
    fi
done

# Check for Python 3
if ! command -v python3 >/dev/null 2>&1; then
    echo "python3 not found. Install it with:"
    echo "  sudo apt update && sudo apt install python3 python3-venv python3-pip"
    exit 1
fi

# Create the virtual environment the first time
if [ ! -d venv ]; then
    echo "Creating virtual environment..."
    if ! python3 -m venv venv; then
        rm -rf venv
        echo "Could not create a virtual environment. Install venv support with:"
        echo "  sudo apt install python3-venv"
        exit 1
    fi
fi

source venv/bin/activate

echo "Installing dependencies (quick if already installed)..."
pip install --quiet -r requirements.txt

echo "Starting the dashboard at http://localhost:8501  (press Ctrl+C to stop)"
streamlit run app.py "$@"
