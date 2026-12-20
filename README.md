# Ishani OS

## What it does

A local Flask workspace for tasks, memories, decisions and weekly reviews. SQLite persists records and supports recovery from Trash.

## Quickstart

```sh
python -m pip install -r requirements.txt
python app.py
python -m unittest discover -s tests
```

## Architecture & trade-offs

Flask routes render Jinja templates backed by local SQLite; recoverable records use soft deletion. Optional Ollama is local and not needed for core flows. Do not commit personal database files or uploads. Back up the database separately; there is no cloud sync.

## Live demo / proof

[Portfolio walkthrough](https://arni1596.github.io/projects/ishani-os/). Open http://127.0.0.1:5000 and try creating, editing, deleting and restoring a sample task.
