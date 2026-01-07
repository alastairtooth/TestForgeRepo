#!/bin/bash
set -eo pipefail

# Stop the Engram Library webserver running on port 8000

# Help text
if [[ "${1:-}" == "--help" || "${1:-}" == "-h" ]]; then
    echo "Usage: $0"
    echo ""
    echo "Stop the Engram Library webserver running on port 8000."
    echo ""
    echo "Options:"
    echo "  --help, -h    Show this help"
    exit 0
fi

PID=$(lsof -ti :8000 || true)

if [ -z "$PID" ]; then
    echo "No webserver running on port 8000"
else
    kill "$PID"
    echo "Stopped library webserver (PID: $PID)"
fi
