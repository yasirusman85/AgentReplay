<div align="center">

# 🎥 AgentReplay 🔄

<pre>
     ⏮️   🎬   ⏭️
    ____________
   |  [ CLAP ]  |
   |  REPLAY    |
   |  SESSION   |
   |____________|
       |  |
      REWIND → PLAY → INVESTIGATE
</pre>

**Replay failed coding-agent sessions to reproduce bugs and investigate failures.**

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![MIT License](https://img.shields.io/badge/License-MIT-green.svg)
![Status](https://img.shields.io/badge/Status-Alpha-yellow.svg)

</div>

---

## 🎯 You know the problem.

The agent wrote a script, edited three files, ran two shell commands — and then it failed. You ask "what went wrong?" and all you have is a final error message. AgentReplay is the rewind button for agent failures. Record every tool call, file change, decision, LLM call, and error into a session log. When something breaks, replay the events in order and find exactly where things went wrong.

---

## 📊 Numbers

- **5 event types** — tool_call, file_change, decision, error, llm_call
- **3 CLI commands** — record, replay, investigate
- **2 core classes** — SessionRecorder and SessionReplayer
- **1 format** — JSON session logs

---

## ✨ What it does

AgentReplay captures the full trace of a coding agent's work — tool calls, file changes, decisions, LLM calls, and errors — into a session log. When a session fails, you can replay the recorded events in order, pinpoint exactly where things went wrong, and investigate the surrounding context to reproduce the bug.

---

## 🚀 Features

| Feature | What it gives you |
|---------|-------------------|
| 🎬 **Record sessions** | Capture tool calls, file changes, decisions, LLM calls, and errors |
| 💾 **Save & load** | Serialize sessions to JSON and load them back |
| ⏩ **Replay** | Iterate events in order, optionally filtered by event type |
| 🎯 **Replay to point** | Replay events up to a specific event ID |
| 🔍 **Failure detection** | Find all error events in a session |
| 🕵️ **Investigate** | Show error events with surrounding context via the CLI |
| 🧱 **Simple API** | `SessionRecorder` and `SessionReplayer` classes |
| 🖥️ **CLI** | `record`, `replay`, and `investigate` subcommands |

---

## 🛠 Installation

```bash
git clone https://github.com/yasirusman85/AgentReplay.git
cd AgentReplay
pip install -r requirements.txt
```

---

## ⚡ Quick start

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

### CLI

```bash
# Record a simulated session
python -m agentreplay.cli record -o session.json

# Replay all events in order
python -m agentreplay.cli replay session.json

# Investigate failures with context
python -m agentreplay.cli investigate session.json
```

---

## 📋 Example session JSON structure

```json
{
  "session_id": "session-001",
  "events": [
    {
      "event_id": 1,
      "event_type": "tool_call",
      "payload": {"tool": "read_file", "path": "src/main.py"},
      "timestamp": 1734567890.123
    },
    {
      "event_id": 2,
      "event_type": "error",
      "payload": {"error": "PermissionError", "message": "Access denied"},
      "timestamp": 1734567891.456
    }
  ]
}
```

---

## 🔀 Flow

```mermaid
flowchart LR
    A[Agent session runs] -->|record| B[SessionRecorder]
    B -->|save| C[session.json]
    C -->|load| D[SessionReplayer]
    D -->|replay| E[Reproduce bug]
    D -->|find_failures| F[Investigate failure]
```

---

## 💻 CLI examples

| Command | Description |
|---------|-------------|
| `python -m agentreplay.cli record -o session.json` | Record a simulated session to a file |
| `python -m agentreplay.cli replay session.json` | Print all events in order |
| `python -m agentreplay.cli investigate session.json` | Show error events and context |

---

## 📖 API reference

| Class | Method | Description |
|-------|--------|-------------|
| `SessionRecorder` | `start_session(session_id)` | Begin a new session |
| `SessionRecorder` | `end_session(session_id)` | End and clear a session |
| `SessionRecorder` | `record_event(session_id, event_type, payload, timestamp)` | Record a single event |
| `SessionRecorder` | `save_session(session_id, path)` | Serialize session to JSON |
| `SessionRecorder` | `load_session(path)` | Deserialize session from JSON |
| `SessionReplayer` | `load(path)` | Load a recorded session |
| `SessionReplayer` | `replay(session, event_type=None)` | Yield events in order, optionally filtered |
| `SessionReplayer` | `replay_to_point(session, up_to_event_id)` | Replay up to a specific event |
| `SessionReplayer` | `find_failures(session)` | Return all error events |

---

## 🗺 Roadmap

- [x] Session recording and JSON serialization
- [x] Replay with event-type filtering
- [x] Failure detection
- [x] CLI with record/replay/investigate
- [ ] Web UI for visual session investigation
- [ ] Diff view of file changes across events
- [ ] Plugin system for custom event types

---

## 🤝 Contributing

Contributions are welcome! Open an issue or submit a pull request.

1. Fork the repo
2. Create your feature branch (`git checkout -b feature/foo`)
3. Commit your changes
4. Push to the branch (`git push origin feature/foo`)
5. Open a pull request

---

## ❓ FAQ

**What event types are recorded?**
`tool_call`, `file_change`, `decision`, `error`, and `llm_call`.

**Can I replay only part of a session?**
Yes — use `replay_to_point(session, up_to_event_id)` to replay up to a specific event.

**What format are sessions stored in?**
JSON — easy to version control, diff, and share.

---

## 📄 License

MIT License

---

Made with ❤️ for debugging agent failures.
