
"""
KIRO Memory System 1.0
Stores object observations and scene descriptions.

No motor or actuator commands.
"""

import json
import os
import time

from datetime import datetime, timezone


MEMORY_FILE = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "kiro_memory.json"
)

MAX_RECORDS = 500
SAVE_INTERVAL = 5


class KiroMemory:

    def __init__(self):

        self.history = []
        self.last_saved = 0
        self.last_signature = None

        self.load()

    def load(self):

        if not os.path.exists(MEMORY_FILE):
            print("[MEMORY] Creating new memory", flush=True)
            return

        try:

            with open(MEMORY_FILE, "r", encoding="utf-8") as file:
                data = json.load(file)

            self.history = data.get("observations", [])

            print(
                f"[MEMORY] Loaded {len(self.history)} memories",
                flush=True
            )

        except (OSError, json.JSONDecodeError) as error:

            print("[MEMORY ERROR]", repr(error), flush=True)

            self.history = []

    def save(self):

        data = {
            "robot": "KIRO",
            "version": 1,
            "observations": self.history[-MAX_RECORDS:]
        }

        temporary_file = MEMORY_FILE + ".tmp"

        try:

            with open(
                temporary_file,
                "w",
                encoding="utf-8"
            ) as file:

                json.dump(
                    data,
                    file,
                    indent=2,
                    ensure_ascii=False
                )

            os.replace(temporary_file, MEMORY_FILE)

        except OSError as error:

            print("[MEMORY SAVE ERROR]", repr(error), flush=True)

    def remember_scene(self, detections, description):

        now = time.time()

        objects = []

        for detection in detections:

            objects.append({
                "name": detection["name"],
                "track_id": detection.get("track_id"),
                "confidence": round(
                    float(detection["confidence"]),
                    3
                )
            })

        objects.sort(
            key=lambda item: (
                item["name"],
                item["track_id"] or 0
            )
        )

        signature = tuple(
            (
                item["name"],
                item["track_id"]
            )
            for item in objects
        )

        changed = signature != self.last_signature

        if not changed and now - self.last_saved < SAVE_INTERVAL:
            return

        observation = {
            "time": datetime.now(
                timezone.utc
            ).isoformat(),

            "objects": objects,

            "description": description
        }

        self.history.append(observation)

        self.history = self.history[-MAX_RECORDS:]

        self.last_signature = signature
        self.last_saved = now

        self.save()

        print(
            f"[MEMORY] Remembered: {description}",
            flush=True
        )

    def recent_observations(self, limit=5):

        return self.history[-limit:]

    def object_history(self, object_name):

        object_name = object_name.lower()

        results = []

        for observation in self.history:

            for item in observation["objects"]:

                if item["name"].lower() == object_name:
                    results.append(observation)
                    break

        return results

    def summary(self):

        if not self.history:
            return "I haven't remembered anything yet."

        latest = self.history[-1]

        return (
            f"My latest observation was: "
            f"{latest['description']}. "
            f"I have {len(self.history)} saved observations."
        )
