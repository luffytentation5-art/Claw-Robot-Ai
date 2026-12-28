
"""
KIRO Scene Intelligence
Converts object detections into a readable scene description.
"""

from collections import Counter


def describe_scene(detections):
    if not detections:
        return "I cannot identify any objects right now."

    counts = Counter(
        detection["name"] for detection in detections
    )

    parts = []

    for name, count in sorted(counts.items()):
        if count == 1:
            parts.append(f"1 {name}")
        else:
            parts.append(f"{count} {pluralize(name)}")

    if len(parts) == 1:
        objects = parts[0]
    elif len(parts) == 2:
        objects = f"{parts[0]} and {parts[1]}"
    else:
        objects = ", ".join(parts[:-1])
        objects += f", and {parts[-1]}"

    return f"I can see {objects}."


def pluralize(name):
    irregular = {
        "person": "people",
        "mouse": "mice",
    }

    if name in irregular:
        return irregular[name]

    if name.endswith(("s", "x", "ch", "sh")):
        return name + "es"

    if name.endswith("y") and len(name) > 1:
        if name[-2] not in "aeiou":
            return name[:-1] + "ies"

    return name + "s"
