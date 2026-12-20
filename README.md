<h1 align="center">AgentReplay</h1>

<p align="center"><em>Your agent failed. Its only testimony is the last error message.</em></p>

<p align="center">
<img src="https://img.shields.io/badge/python-3-111111?style=flat-square" alt="Python 3">
<img src="https://img.shields.io/badge/runtime%20deps-0-111111?style=flat-square" alt="runtime deps-0">
<img src="https://img.shields.io/github/stars/yasirusman85/AgentReplay?style=flat-square&color=111111&label=stars" alt="GitHub stars">
</p>

<p align="center"><strong>Records a coding agent's session to JSON, so you can replay it and find where it failed.</strong><br><sub>Standard library only. No API key. No network calls.</sub></p>

---

You know the situation. The agent edited three files, ran two shell commands, and then it broke. You ask what went wrong and all you have is a final error. AgentReplay keeps the rest: tool calls, file changes, decisions, LLM calls and errors go into one session log, in order.

AgentReplay records the session, saves it as JSON, and lets you replay it event by event.

---

## Before / after

Without a trace, the failure is one line:

```
PermissionError: Access denied to src/main.py
```

With a trace, `investigate` tells you which event failed and what the agent was doing:

```
$ python -m agentreplay.cli investigate session.json
Investigating session: simulated-session-001
Found 1 error event(s)
  Error at event 6: {'error': 'PermissionError', 'message': 'Access denied to src/main.py'}
```

Replay the same session and you get the event order:

```
$ python -m agentreplay.cli replay session.json
Replaying session: simulated-session-001
  [1 (tool_call)] 1797765306.8776612
  [2 (file_change)] 1797765307.8776612
  [3 (decision)] 1797765308.8776612
  [4 (llm_call)] 1797765309.8776612
  [5 (tool_call)] 1797765310.8776612
  [6 (error)] 1797765311.8776612
  [7 (decision)] 1797765312.8776612
  [8 (tool_call)] 1797765313.8776612
```

The timestamps above are from a real run and will differ on your machine.

---

## How it works

1. **Start a session.** `SessionRecorder.start_session(session_id)` opens an empty event list.
2. **Record events in order.** Each call to `record_event` appends an event with an `event_id` (1, 2, 3, ... within the session), an `event_type`, a `payload` and a `timestamp`.
3. **Save.** `save_session(session_id, path)` writes `{"session_id": ..., "events": [...]}` as JSON.
4. **Load.** `SessionReplayer.load(path)` reads the JSON back.
5. **Replay.** `replay(session)` yields events in order. Pass `event_type` to filter, or use `replay_to_point(session, event_id)` to stop at an event.
6. **Find failures.** `find_failures(session)` returns every event whose type is `error`.

The recorder accepts any string as `event_type` and does not validate it. The types below are the ones the built-in `record` command writes:

| Event type | Example payload in `record` |
|------------|-----------------------------|
| `tool_call` | `{"tool": "read_file", "args": {"path": "src/main.py"}}` |
| `file_change` | `{"file": "src/main.py", "change": "added import os"}` |
| `decision` | `{"decision": "use asyncio for file I/O", "by": "agent"}` |
| `llm_call` | `{"model": "gpt-4", "tokens": 1250}` |
| `error` | `{"error": "PermissionError", "message": "Access denied to src/main.py"}` |

---

## Install

```bash
git clone https://github.com/yasirusman85/AgentReplay.git
cd AgentReplay
```

Run the CLI from the repo root with `python -m agentreplay.cli`. There is nothing to install: `requirements.txt` is empty and the package imports only the standard library. To use the classes from another project, add the clone to `PYTHONPATH` or copy the `agentreplay/` folder.

Tests use pytest, which is not listed anywhere in the repo:

```bash
python -m pytest
```

That was it.

---

## Usage

| Command | What it does |
|---------|--------------|
| `python -m agentreplay.cli record [-o OUTPUT]` | Write the built-in sample session to `OUTPUT` (default `session.json`) |
| `python -m agentreplay.cli replay SESSION` | Print each event's id, type and timestamp, in order |
| `python -m agentreplay.cli investigate SESSION` | Print the number of error events, then each one's id and payload |
| `python -m agentreplay.cli --help` | Show help. With no subcommand, help is printed and the exit code is 1 |

`record` does not watch a running agent. It writes a fixed sample session (id `simulated-session-001`) so you can try the other two commands. To capture a real session, call the Python API from your agent code.

### Python API

```python
from agentreplay.recorder import SessionRecorder
from agentreplay.replayer import SessionReplayer
import time

recorder = SessionRecorder()
recorder.start_session("session-001")
recorder.record_event("session-001", "tool_call", {"tool": "read_file", "path": "src/main.py"}, time.time())
recorder.record_event("session-001", "error", {"error": "PermissionError", "message": "Access denied"}, time.time())
recorder.save_session("session-001", "session.json")

replayer = SessionReplayer()
session = replayer.load("session.json")

for event in replayer.replay(session):
    print(event["event_type"], event["payload"])

failures = replayer.find_failures(session)
print("Failures:", failures)
```

| Class | Method | Description |
|-------|--------|-------------|
| `SessionRecorder` | `start_session(session_id)` | Begin a session with an empty event list |
| `SessionRecorder` | `end_session(session_id)` | Delete the session from memory |
| `SessionRecorder` | `record_event(session_id, event_type, payload, timestamp)` | Append an event. Raises `ValueError` if the session was not started |
| `SessionRecorder` | `save_session(session_id, path)` | Write the session to a JSON file |
| `SessionRecorder` | `load_session(path)` | Read a JSON file into the recorder and return its events |
| `SessionReplayer` | `load(path)` | Read a session JSON file and return it as a dict |
| `SessionReplayer` | `replay(session, event_type=None)` | Yield events in order, optionally filtered by type |
| `SessionReplayer` | `replay_to_point(session, up_to_event_id)` | Return events up to and including `up_to_event_id` |
| `SessionReplayer` | `find_failures(session)` | Return all events of type `error` |

The session file format:

```json
{
  "session_id": "session-001",
  "events": [
    {"event_id": 1, "event_type": "tool_call", "payload": {"tool": "read_file", "path": "src/main.py"}, "timestamp": 1734567890.123},
    {"event_id": 2, "event_type": "error", "payload": {"error": "PermissionError", "message": "Access denied"}, "timestamp": 1734567891.456}
  ]
}
```

---

## CI

Not applicable. The repo has no CI workflow, and the CLI prints plain text, not JSON or SARIF.

---

## FAQ

**Does it call an LLM or the network?**
No. It reads and writes JSON files and uses only the standard library. No API key is needed.

**Does it record my agent automatically?**
No. Nothing hooks into an agent. You call `record_event` yourself. The `record` command writes a fixed sample session.

**What do the exit codes mean?**
`0` means success. `1` means no subcommand was given, or the session file does not exist (the second case prints a `FileNotFoundError` traceback).

**Can I replay only part of a session?**
Yes. `replay_to_point(session, up_to_event_id)` returns the events up to and including that id. If the id is not in the session, every event is returned.

**Does it know why the agent did what it did?**
No. It remembers what you recorded. If the agent never logged its decisions, the replay will not have them either.

---

## License

No license file yet.
