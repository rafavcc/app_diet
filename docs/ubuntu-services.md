# Running app_diet as a service (Ubuntu / WSL)

app_diet runs as **one systemd user service**, `app-diet`, which starts both parts through `run.sh`:

| Part | Command | Listens on |
|---|---|---|
| Backend (FastAPI) | `backend/.venv/bin/python -m uvicorn main:app` | `127.0.0.1:8000` |
| Frontend (NiceGUI) | `frontend/.venv/bin/python main.py` | `0.0.0.0:8080` |

If either process exits, `run.sh` exits too, and systemd (`Restart=always`) restarts the whole app.

## Unit file

`~/.config/systemd/user/app-diet.service`:

```ini
[Unit]
Description=app_diet (backend API :8000 + NiceGUI frontend :8080)
After=network.target

[Service]
Type=simple
WorkingDirectory=%h/app_diet
ExecStart=%h/app_diet/run.sh
Restart=always
RestartSec=5

[Install]
WantedBy=default.target
```

User services start at boot only when lingering is enabled (it is): `loginctl enable-linger $USER`.

## Daily use

```bash
systemctl --user restart app-diet      # after editing code (running processes don't pick up edits)
systemctl --user status app-diet
journalctl --user -u app-diet -f       # logs from both parts
```

## Setting up from scratch

```bash
cd ~/app_diet
python3 -m venv backend/.venv  && backend/.venv/bin/pip install -r backend/requirements.txt
python3 -m venv frontend/.venv && frontend/.venv/bin/pip install -r frontend/requirements.txt
chmod +x run.sh
systemctl --user daemon-reload
systemctl --user enable --now app-diet
```

The database is `backend/food_intake.db`. It is gitignored: back it up, never commit it.
