
#!/bin/bash

cd "$(dirname "$0")"

source .venv/bin/activate

python -m backend.watcher &
WATCHER_PID=$!

python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000 --ws wsproto &
BACKEND_PID=$!

cd frontend

npm run dev &
FRONTEND_PID=$!

trap 'kill $WATCHER_PID $BACKEND_PID $FRONTEND_PID 2>/dev/null; exit' INT TERM

wait