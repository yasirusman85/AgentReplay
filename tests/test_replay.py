import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from agentreplay.recorder import SessionRecorder
from agentreplay.replayer import SessionReplayer


def test_record_and_save():
    recorder = SessionRecorder()
    recorder.start_session("s1")
    recorder.record_event("s1", "tool_call", {"tool": "read"}, 1.0)
    recorder.record_event("s1", "error", {"error": "boom"}, 2.0)
    path = os.path.join(os.path.dirname(__file__), "tmp_session.json")
    recorder.save_session("s1", path)
    assert os.path.exists(path)
    os.remove(path)


def test_load_and_replay():
    recorder = SessionRecorder()
    recorder.start_session("s1")
    recorder.record_event("s1", "tool_call", {"tool": "read"}, 1.0)
    recorder.record_event("s1", "decision", {"decision": "x"}, 2.0)
    path = os.path.join(os.path.dirname(__file__), "tmp_session2.json")
    recorder.save_session("s1", path)

    replayer = SessionReplayer()
    session = replayer.load(path)
    events = list(replayer.replay(session))
    assert len(events) == 2
    assert events[0]["event_type"] == "tool_call"
    assert events[1]["event_type"] == "decision"
    os.remove(path)


def test_find_failures():
    recorder = SessionRecorder()
    recorder.start_session("s1")
    recorder.record_event("s1", "tool_call", {"tool": "read"}, 1.0)
    recorder.record_event("s1", "error", {"error": "boom"}, 2.0)
    recorder.record_event("s1", "error", {"error": "crash"}, 3.0)
    path = os.path.join(os.path.dirname(__file__), "tmp_session3.json")
    recorder.save_session("s1", path)

    replayer = SessionReplayer()
    session = replayer.load(path)
    failures = replayer.find_failures(session)
    assert len(failures) == 2
    assert failures[0]["payload"]["error"] == "boom"
    assert failures[1]["payload"]["error"] == "crash"
    os.remove(path)
