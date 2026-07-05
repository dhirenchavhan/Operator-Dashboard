# ParkHive Operator Dashboard

A full-stack CRUD web app that lets parking-lot operators register their lot and update
real-time availability — the data source the [WhatsApp bot](../01-whatsapp-parking-bot) queries.

## Architecture
```
frontend/index.html (vanilla JS, fetch API)
        │  REST calls
        ▼
backend/app.py (Flask + SQLite)
        │
        ▼
operators.db (auto-created on first run)
```

## API
| Method | Endpoint                              | Description                    |
|--------|----------------------------------------|---------------------------------|
| GET    | `/api/lots?zone=Koramangala`           | List lots, optionally by zone   |
| POST   | `/api/lots`                            | Register a new lot              |
| PATCH  | `/api/lots/<id>/availability`          | Update available slot count     |
| DELETE | `/api/lots/<id>`                       | Remove a lot                    |

## Run it
```bash
cd backend
pip install -r requirements.txt
python app.py          # serves API on http://localhost:5001
```
Then open `frontend/index.html` directly in your browser (double-click, or `python -m http.server`
from the `frontend/` folder). It polls the API every 5s to simulate real-time updates.

## Why this exists
ParkHive's model depends on operators keeping availability current. This dashboard is the
operator-facing "Gain Creator" referenced in the pitch deck's value-map slide — verified operators
+ real-time updates + zero extra hardware.

## Tech stack
Python, Flask, SQLite, vanilla JavaScript (fetch API), REST.

## Possible extensions
- Add operator authentication (JWT)
- WebSocket push instead of polling for true real-time sync
- Rate-limit availability updates to prevent abuse
