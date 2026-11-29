# Food Intake

A self-hosted food diary that tracks calories and macros. A FastAPI backend stores the data in SQLite, and a NiceGUI frontend talks to it over HTTP, so the whole app is written in Python.

## Features

- **Today:** log foods by meal and weight, with daily calorie and macro totals
- **Foods:** a library of foods with macros per 100 g and favourites
- **Copy:** repeat the meals of another day
- **Trends:** 7, 30 and 90 day averages and charts
- Optional daily goals and a dark mode

## How it works

```text
Browser -> NiceGUI frontend (:8080) -> FastAPI backend (:8000) -> SQLite
```

- Calories are derived from macros (4 kcal/g carbs and protein, 9 kcal/g fat) in `backend/services/macros.py`.
- Database constraints reject negative macros, foods with over 100 g of macros per 100 g, and entries with no weight.
- A food that is in use cannot be deleted by accident: the API answers `409`.
- The frontend polls `/health` and shows a banner when the backend is down.

## Run it

Requires Linux and Python 3.12.

```bash
git clone https://github.com/rafavcc/app_diet.git
cd app_diet
python3 -m venv backend/.venv
backend/.venv/bin/pip install -r backend/requirements.txt
python3 -m venv frontend/.venv
frontend/.venv/bin/pip install -r frontend/requirements.txt

FOOD_INTAKE_HOST=127.0.0.1 ./run.sh
```

Open http://127.0.0.1:8080. The API docs are at http://127.0.0.1:8000/docs.

To load the sample foods, with the app running:

```bash
cd frontend && .venv/bin/python scripts/import_foods.py
```

## Tests

```bash
cd backend && .venv/bin/python -m pytest
```

The tests use a temporary database.

## Security

There is no login. `run.sh` listens on every network interface unless `FOOD_INTAKE_HOST` is set, so use it only on a network you trust.
The key that signs browser sessions is generated on first run in `frontend/.nicegui/`, which is not tracked by git. Set `FOOD_INTAKE_SECRET` to use your own.
