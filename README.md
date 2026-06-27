# Task & Ticket Manager

A fully local desktop application for managing tasks and support/bug/feature tickets. No cloud, no network calls — all data lives on your machine.

## Tech Stack

| Layer | Library |
|-------|---------|
| GUI | CustomTkinter (built on tkinter) |
| Storage | TinyDB (local JSON file) |
| Models | Pydantic v2 |

## Setup

```bash
python -m venv .venv
source .venv/bin/activate       # Linux / macOS
# .venv\Scripts\activate        # Windows

pip install -r requirements.txt
python main.py
```

## Data Location

| Platform | Path |
|----------|------|
| Linux | `~/.local/share/TaskTicketManager/db.json` |
| macOS | `~/Library/Application Support/TaskTicketManager/db.json` |
| Windows | `%LOCALAPPDATA%\TaskTicketManager\db.json` |

## Features

- **Tasks** — create, edit, delete; filter by status; one-click "Done"
- **Tickets** — create, edit, delete; filter by status and type; "Analyse" action with notes
- Full-text search by title or tags
- Dark / light mode toggle
- Keyboard shortcuts: `Ctrl+N` → new task/ticket, `Escape` → close dialog
- Persists every change immediately — no Save button needed

## Project Structure

```
├── main.py               Entry point
├── models/               Pydantic data models (Task, Ticket)
├── storage/              TinyDB repositories (CRUD, no logic in UI)
├── ui/
│   ├── theme.py          Colours, fonts, sizes — single source of truth
│   ├── app.py            Main window + navigation
│   ├── task_view.py      Tasks panel
│   ├── ticket_view.py    Tickets panel
│   ├── components/       Reusable card widgets
│   └── dialogs/          Modal forms (add/edit/analyse)
└── requirements.txt
```
