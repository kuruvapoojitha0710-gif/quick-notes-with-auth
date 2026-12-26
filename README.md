# Quick Notes — Flask + SQLite + Login

A one-page note application with account sign-up/login, private per-user notes, and SQLite persistence. It also preserves the VirtualWorks Task 1 `/notes` API contract and checker compatibility.

## Features
- Create an account and log in; passwords are stored as secure hashes, not plain text.
- Each signed-in user sees only their own notes.
- Add notes without reloading the page; newest notes appear first.
- Server-side validation rejects empty, whitespace-only, and over-1000-character notes.
- SQLite stores accounts and notes across server restarts.
- `/notes` remains compatible with the supplied Task 1 checker. Requests without a login session use a separate guest namespace (`user_id=0`).

## Requirements
Python 3.9+ and pip.

## Setup and run (Windows PowerShell)
```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python app.py
```
Open http://127.0.0.1:5000.

## Setup and run (macOS/Linux)
```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python app.py
```
Open http://127.0.0.1:5000.

For deployment, set a strong random `SECRET_KEY` environment variable. The fallback key is only for local development.

## Routes
| Method | Route | Purpose |
|---|---|---|
| GET | `/` | Serves the single-page app |
| POST | `/signup` | Creates account; JSON `{ "username": "...", "password": "..." }` |
| POST | `/login` | Starts session using username/password |
| POST | `/logout` | Ends current session |
| GET | `/api/me` | Returns current login state |
| GET | `/notes` | Returns current user's notes newest first |
| POST | `/notes` | Saves `{ "text": "..." }`; returns 201 or validation 400 |

## Task 1 checker
Start the server in one terminal. In a second terminal run:
```powershell
python check_notes.py
```
Then stop and restart the server, and run:
```powershell
python check_notes.py --after-restart
```
The checker makes requests without signing in, so its test notes are stored separately in the guest namespace. The browser UI uses the signed-in user's own note list.

## Screenshot
Run the app, create a test account, add a few sample notes, and save a browser screenshot as `screenshot.png` in this folder. Add it here:
```markdown
![Quick Notes application](screenshot.png)
```

## GitHub submission
Create a public GitHub repository and upload the project files, including `README.md` and your screenshot. Do not upload `.venv/`, `__pycache__/`, or `notes.db` if it contains personal information. The database is created automatically on first run.
