import json


class SessionReplayer:
    def load(self, path):
        with open(path, "r") as f:
            return json.load(f)

    def replay(self, session, event_type=None):
        for event in session.get("events", []):
            if event_type is None or event.get("event_type") == event_type:
                yield event

    def replay_to_point(self, session, up_to_event_id):
        result = []
        for event in session.get("events", []):
            result.append(event)
            if event.get("event_id") == up_to_event_id:
                break
        return result

    def find_failures(self, session):
        return [event for event in session.get("events", []) if event.get("event_type") == "error"]
