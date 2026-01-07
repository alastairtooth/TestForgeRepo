#!/bin/bash
set -euo pipefail

# Start a local webserver to serve the Engram Library
# Access at http://localhost:8000

# Help text
if [[ "${1:-}" == "--help" || "${1:-}" == "-h" ]]; then
    echo "Usage: $0"
    echo ""
    echo "Start the Engram Library webserver at http://localhost:8000"
    echo ""
    echo "Options:"
    echo "  --help, -h    Show this help"
    exit 0
fi

PORT=8000
LIBRARY_DIR="$(dirname "$0")/../library"

# Check if server is actually responding (not just a stale process)
is_responding() {
    curl -s --max-time 2 "http://localhost:$PORT/" > /dev/null 2>&1
}

# Kill any process on the port
kill_on_port() {
    local pids
    pids=$(lsof -ti :"$PORT" 2>/dev/null || true)
    if [ -n "$pids" ]; then
        echo "$pids" | xargs -r kill -9 2>/dev/null || true
        sleep 1
    fi
}

# Check if already running and responsive
if lsof -ti :"$PORT" > /dev/null 2>&1; then
    if is_responding; then
        echo "Library webserver already running on port $PORT"
        exit 0
    else
        echo "Stale process on port $PORT, restarting..."
        kill_on_port
    fi
fi

# Start the server in background
cd "$LIBRARY_DIR"
nohup python3 -m http.server "$PORT" > /dev/null 2>&1 &

# Wait for it to be ready
echo "Starting library webserver..."
for _ in {1..10}; do
    if is_responding; then
        echo "Library webserver running at http://localhost:$PORT"
        exit 0
    fi
    sleep 0.5
done

echo "ERROR: Library webserver failed to start"
exit 1
