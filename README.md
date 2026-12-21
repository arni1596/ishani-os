# Ishani OS

Ishani OS takes tasks, notes, reflections, decisions, and weekly-review text from a local Flask UI and writes those records to a SQLite file on disk. It exists so that work stays on the machine, including items moved to Trash that can be restored later.

## Run It Locally

```sh
git clone https://github.com/arni1596/ishani-os.git
cd ishani-os && python3 -m venv .venv && . .venv/bin/activate && python -m pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000. Workspace chat and file analysis call a local Ollama server at `http://localhost:11434` with model `llama3`; the dashboard, memory, decision, review, and trash flows run without it.

## How It Works & Trade-offs

- Flask routes render Jinja templates. `init_db()` runs on import, creates `database.db` in the process working directory, and adds missing columns with `ALTER TABLE` so older files keep working.
- SQLite uses the default rollback journal (`PRAGMA journal_mode` is `delete`). Connections do not set `PRAGMA foreign_keys=ON`, so the declared folder/thread foreign keys are not enforced.
- Deletes set `deleted_at` to `datetime.now().isoformat()` (naive local time, no offset). Restore clears `deleted_at` by primary key. Titles are not unique, so two tasks can share the same text and restore cannot collide on ID.
- Restoring a folder also clears `deleted_at` on every thread with that `folder_id`, including threads that were deleted on their own.
- Pattern Check and Decision Guide score keywords in process. Weekly reviews store wins, lessons, and next steps as JSON text. Memory search loads active memories and the latest 80 chat rows, then filters with Python substring checks.
- `python app.py` starts Flask with `debug=True` on the default local bind. There is no login, no second writer process, and no extra indexes beyond primary keys. A larger history means full-table reads, a single SQLite writer, and a growing `chat_history` table. Concurrent browsers on one file will serialize writes and can hit `database is locked`.

## Verification

This repository has no pytest suite. Import and HTTP checks against the running app:

```text
$ python3 -c "from app import app; c=app.test_client();
print('GET /', c.get('/').status_code)
print('POST /add-task', c.post('/add-task', data={'title':'Pay Q3 contractor invoice #4419 before 17:00 IST','priority':'High'}).status_code)
print('POST /restore/not_a_table/1', c.post('/restore/not_a_table/1').status_code)"
GET / 200
POST /add-task 302
POST /restore/not_a_table/1 400

$ curl -sS -o /dev/null -w "GET / %{http_code}\n" http://127.0.0.1:5000/
GET / 200
$ curl -sS -D - -o /dev/null -X POST http://127.0.0.1:5000/add-task \
    --data-urlencode "title=Renew TLS cert for staging.example.net by 2026-12-31T23:59:00+05:30" \
    --data-urlencode "priority=High"
HTTP/1.1 302 FOUND
Location: /
$ curl -sS -o /dev/null -w "/memory %{http_code}\n" http://127.0.0.1:5000/memory
/memory 200
$ curl -sS -o /dev/null -w "/trash %{http_code}\n" http://127.0.0.1:5000/trash
/trash 200
```

Public walkthrough: https://arni1596.github.io/projects/ishani-os/
