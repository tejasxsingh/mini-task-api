# Tejas Mini Task API

Ultra-simple Flask backend with 5 routes and SQLite. Good as a "proof of code."

## Endpoints
- `GET /health` → `{ "status": "ok" }`
- `POST /tasks` → create task with JSON: `{ "title": "Study" }`
- `GET /tasks` → list all tasks
- `GET /tasks/<id>` → get a task
- `PUT /tasks/<id>` → update (title and/or is_done)
- `DELETE /tasks/<id>` → delete a task

## Run locally
```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Open: `http://localhost:5000/health`

## Quick curl demo
```bash
# Health
curl -s http://localhost:5000/health

# Create
curl -s -X POST http://localhost:5000/tasks -H "Content-Type: application/json" -d '{"title":"Study"}'

# List
curl -s http://localhost:5000/tasks

# Update
curl -s -X PUT http://localhost:5000/tasks/1 -H "Content-Type: application/json" -d '{"is_done": true}'

# Delete
curl -s -X DELETE http://localhost:5000/tasks/1
```
