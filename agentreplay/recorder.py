import json


class SessionRecorder:
    def __init__(self):
        self.sessions = {}

    def start_session(self, session_id):
        self.sessions[session_id] = []

    def end_session(self, session_id):
        if session_id in self.sessions:
            del self.sessions[session_id]

    def record_event(self, session_id, event_type, payload, timestamp):
        if session_id not in self.sessions:
            raise ValueError("Session not started: " + session_id)
        event = {
            "event_id": len(self.sessions[session_id]) + 1,
            "event_type": event_type,
            "payload": payload,
            "timestamp": timestamp,
        }
        self.sessions[session_id].append(event)
        return event

    def save_session(self, session_id, path):
        if session_id not in self.sessions:
            raise ValueError("Session not started: " + session_id)
        data = {"session_id": session_id, "events": self.sessions[session_id]}
        with open(path, "w") as f:
            json.dump(data, f, indent=2)

    def load_session(self, path):
        with open(path, "r") as f:
            data = json.load(f)
        self.sessions[data["session_id"]] = data["events"]
        return self.sessions[data["session_id"]]
