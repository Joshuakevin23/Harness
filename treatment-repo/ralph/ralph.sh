#!/usr/bin/env bash
# Ralph wrapper script

# Exit on error
set -e

# Find the directory of this script
DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"

# Run the python runner from the repository root
python "$DIR/ralph.py" "$@"
