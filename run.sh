#!/usr/bin/env bash
# Starts app_diet: backend API (127.0.0.1:8000) + NiceGUI frontend (0.0.0.0:8080).
# If either process exits, the script exits and stops the other, so systemd
# (Restart=always) restarts the whole app. Used by ~/.config/systemd/user/app-diet.service.
set -u
cd "$(dirname "$(readlink -f "$0")")"

export PYTHONUNBUFFERED=1
export DIET_API="${DIET_API:-http://127.0.0.1:8000}"
export FOOD_INTAKE_HOST="${FOOD_INTAKE_HOST:-0.0.0.0}"

trap 'kill 0' EXIT

(cd backend && exec .venv/bin/python -m uvicorn main:app --host 127.0.0.1 --port 8000) &
(cd frontend && exec .venv/bin/python main.py) &

wait -n
