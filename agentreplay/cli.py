import argparse
import json
import sys
import time

from .recorder import SessionRecorder
from .replayer import SessionReplayer


def cmd_record(args):
    recorder = SessionRecorder()
    session_id = "simulated-session-001"
    recorder.start_session(session_id)
    base = time.time()
    events = [
        ("tool_call", {"tool": "read_file", "args": {"path": "src/main.py"}}),
        ("file_change", {"file": "src/main.py", "change": "added import os"}),
        ("decision", {"decision": "use asyncio for file I/O", "by": "agent"}),
        ("llm_call", {"model": "gpt-4", "tokens": 1250}),
        ("tool_call", {"tool": "write_file", "args": {"path": "src/main.py"}}),
        ("error", {"error": "PermissionError", "message": "Access denied to src/main.py"}),
        ("decision", {"decision": "retry with elevated permissions", "by": "agent"}),
        ("tool_call", {"tool": "write_file", "args": {"path": "src/main.py"}}),
    ]
    for i, (event_type, payload) in enumerate(events):
        recorder.record_event(session_id, event_type, payload, base + i)
    recorder.save_session(session_id, args.output)
    print("Recorded session " + session_id + " to " + args.output)


def cmd_replay(args):
    replayer = SessionReplayer()
    session = replayer.load(args.session)
    print("Replaying session: " + session.get("session_id", "unknown"))
    for event in replayer.replay(session):
        print("  [{} ({})] {}".format(event.get("event_id"), event.get("event_type"), event.get("timestamp")))


def cmd_investigate(args):
    replayer = SessionReplayer()
    session = replayer.load(args.session)
    failures = replayer.find_failures(session)
    print("Investigating session: " + session.get("session_id", "unknown"))
    print("Found {} error event(s)".format(len(failures)))
    for failure in failures:
        print("  Error at event {}: {}".format(failure.get("event_id"), failure.get("payload")))


def main(argv=None):
    parser = argparse.ArgumentParser(prog="agentreplay", description="AgentReplay CLI")
    subparsers = parser.add_subparsers(dest="command")

    p_record = subparsers.add_parser("record", help="record a simulated session")
    p_record.add_argument("-o", "--output", default="session.json")
    p_record.set_defaults(func=cmd_record)

    p_replay = subparsers.add_parser("replay", help="replay a recorded session")
    p_replay.add_argument("session")
    p_replay.set_defaults(func=cmd_replay)

    p_investigate = subparsers.add_parser("investigate", help="investigate failures in a session")
    p_investigate.add_argument("session")
    p_investigate.set_defaults(func=cmd_investigate)

    args = parser.parse_args(argv)
    if not args.command:
        parser.print_help()
        sys.exit(1)
    args.func(args)


if __name__ == "__main__":
    main()
