
"""
KIRO 3.0 - Integrated Vision, Memory and Conversation

Camera: OV5647
AI: YOLO ONNX Runtime
Tracking: Centroid tracker
Intelligence: Scene Intelligence
Display: Tkinter
Voice: espeak-ng
Memory: KiroMemory

Safety:
- No motor commands.
- No actuator commands.
- No hardware movement.
"""

import time
import threading
import tkinter as tk

from datetime import datetime
from PIL import Image, ImageDraw, ImageFont, ImageTk
from picamera2 import Picamera2

from vision import load_model, detect
from scene_intelligence import describe_scene
from kiro_memory import KiroMemory
from sound_system import KiroSound


ROBOT_NAME = "KIRO"

CAMERA_WIDTH = 640
CAMERA_HEIGHT = 480

GUI_UPDATE_MS = 40
INFERENCE_INTERVAL = 0.15

MAX_TRACK_DISTANCE = 70
MAX_TRACK_AGE = 8


class ObjectTracker:

    def __init__(self):
        self.tracks = {}
        self.next_id = 1

    def update(self, detections):

        for track in self.tracks.values():
            track["age"] += 1

        candidates = []

        for detection_index, detection in enumerate(detections):

            x1, y1, x2, y2 = detection["box"]

            center = (
                (x1 + x2) / 2,
                (y1 + y2) / 2
            )

            for track_id, track in self.tracks.items():

                if track["name"] != detection["name"]:
                    continue

                old_x, old_y = track["center"]

                distance = (
                    (center[0] - old_x) ** 2
                    + (center[1] - old_y) ** 2
                ) ** 0.5

                if distance <= MAX_TRACK_DISTANCE:
                    candidates.append(
                        (distance, detection_index, track_id, center)
                    )

        candidates.sort(key=lambda item: item[0])

        matched_detections = set()
        matched_tracks = set()

        for distance, detection_index, track_id, center in candidates:

            if detection_index in matched_detections:
                continue

            if track_id in matched_tracks:
                continue

            self.tracks[track_id]["center"] = center
            self.tracks[track_id]["age"] = 0

            detections[detection_index]["track_id"] = track_id

            matched_detections.add(detection_index)
            matched_tracks.add(track_id)

        for index, detection in enumerate(detections):

            if index in matched_detections:
                continue

            x1, y1, x2, y2 = detection["box"]

            center = (
                (x1 + x2) / 2,
                (y1 + y2) / 2
            )

            track_id = self.next_id
            self.next_id += 1

            self.tracks[track_id] = {
                "name": detection["name"],
                "center": center,
                "age": 0
            }

            detection["track_id"] = track_id

        expired = [
            track_id
            for track_id, track in self.tracks.items()
            if track["age"] > MAX_TRACK_AGE
        ]

        for track_id in expired:
            del self.tracks[track_id]

        return detections


def draw_detections(image, detections):

    result = image.copy()
    draw = ImageDraw.Draw(result)

    try:
        font = ImageFont.truetype(
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            18
        )
    except OSError:
        font = ImageFont.load_default()

    for detection in detections:

        x1, y1, x2, y2 = detection["box"]

        label = (
            f"ID {detection['track_id']} | "
            f"{detection['name']} "
            f"{detection['confidence']:.0%}"
        )

        draw.rectangle(
            (x1, y1, x2, y2),
            outline="lime",
            width=3
        )

        text_box = draw.textbbox(
            (x1, y1),
            label,
            font=font
        )

        text_height = text_box[3] - text_box[1]
        label_y = max(0, y1 - text_height - 10)

        draw.rectangle(
            (
                x1,
                label_y,
                text_box[2] + 8,
                label_y + text_height + 8
            ),
            fill="black"
        )

        draw.text(
            (x1 + 4, label_y + 4),
            label,
            fill="lime",
            font=font
        )

    return result


class KiroVision:

    def __init__(self, root):

        self.root = root

        self.root.title("KIRO 3.0 - AI Assistant")
        self.root.geometry("850x740")
        self.root.configure(bg="#151515")

        self.closed = False
        self.camera = None
        self.model = None
        self.photo = None

        self.tracker = ObjectTracker()
        self.memory = KiroMemory()
        self.voice = KiroSound(speed=155, volume=100)

        # Protects shared vision and memory data.
        self.data_lock = threading.RLock()

        self.detections = []
        self.scene_description = "Starting KIRO..."
        self.last_inference = 0

        self.build_interface()

        self.root.protocol(
            "WM_DELETE_WINDOW",
            self.close
        )

        self.start()

    def build_interface(self):

        tk.Label(
            self.root,
            text="KIRO",
            font=("Arial", 28, "bold"),
            fg="#00ff88",
            bg="#151515"
        ).pack(pady=12)

        tk.Label(
            self.root,
            text="LIVE AI VISION, MEMORY & CONVERSATION",
            font=("Arial", 11),
            fg="white",
            bg="#151515"
        ).pack()

        self.video = tk.Label(
            self.root,
            bg="black",
            fg="white",
            text="Starting KIRO...",
            font=("Arial", 14)
        )

        self.video.pack(padx=15, pady=10)

        self.status = tk.Label(
            self.root,
            text="Initializing...",
            fg="#00ff88",
            bg="#151515",
            font=("Arial", 12)
        )

        self.status.pack(pady=8)

        tk.Label(
            self.root,
            text="KIRO SAYS",
            font=("Arial", 16, "bold"),
            fg="#00ff88",
            bg="#151515"
        ).pack(pady=(15, 5))

        self.scene_label = tk.Label(
            self.root,
            text="Waiting for camera...",
            fg="white",
            bg="#252525",
            font=("Arial", 14),
            wraplength=780,
            justify="center",
            padx=15,
            pady=18
        )

        self.scene_label.pack(
            fill="x",
            padx=20,
            pady=5
        )

        self.stop_button = tk.Button(
            self.root,
            text="STOP KIRO",
            command=self.close,
            bg="#b22222",
            fg="white",
            font=("Arial", 12, "bold"),
            padx=20,
            pady=8
        )

        self.stop_button.pack(pady=15)

    def start(self):

        try:

            print("[SYSTEM] Starting KIRO 3.0...", flush=True)
            print("[AI] Loading YOLO model...", flush=True)

            self.model = load_model()
            self.tracker = ObjectTracker()

            print("[AI] Model ready", flush=True)
            print("[MEMORY] Memory ready", flush=True)

            print("[CAMERA] Starting OV5647...", flush=True)

            self.camera = Picamera2()

            self.camera.configure(
                self.camera.create_video_configuration(
                    main={
                        "size": (
                            CAMERA_WIDTH,
                            CAMERA_HEIGHT
                        )
                    }
                )
            )

            self.camera.start()
            time.sleep(2)

            print("[SUCCESS] Camera started", flush=True)

            self.status.configure(
                text="KIRO is watching...",
                fg="#00ff88"
            )

            # Terminal conversation runs separately.
            self.chat_thread = threading.Thread(
                target=self.conversation_loop,
                daemon=True
            )
            self.chat_thread.start()

            self.root.after(100, self.capture_loop)

        except Exception as error:

            print("[START ERROR]", repr(error), flush=True)

            self.status.configure(
                text=f"Startup error: {error}",
                fg="#ff5555"
            )

            self.cleanup_camera()

    def capture_loop(self):

        if self.closed:
            return

        try:

            request = self.camera.capture_request()

            try:
                frame = request.make_array("main").copy()
            finally:
                request.release()

            image = Image.fromarray(frame).convert("RGB")
            del frame

            now = time.perf_counter()

            if now - self.last_inference >= INFERENCE_INTERVAL:

                start = time.perf_counter()

                new_detections = detect(
                    self.model,
                    image
                )

                new_detections = self.tracker.update(
                    new_detections
                )

                new_description = describe_scene(
                    new_detections
                )

                elapsed = time.perf_counter() - start

                # Publish the newest camera results.
                with self.data_lock:

                    self.detections = [
                        dict(item) for item in new_detections
                    ]

                    self.scene_description = new_description

                    # Save observations without opening another camera.
                    self.memory.remember_scene(
                        self.detections,
                        self.scene_description
                    )

                self.last_inference = time.perf_counter()

                self.scene_label.configure(
                    text=new_description
                )

                self.status.configure(
                    text=(
                        f"Objects: {len(new_detections)} | "
                        f"AI: {elapsed * 1000:.0f} ms"
                    ),
                    fg="#00ff88"
                )

                print(
                    f"[AI] Objects: "
                    f"{[item['name'] for item in new_detections]}",
                    flush=True
                )

            with self.data_lock:
                display_detections = [
                    dict(item) for item in self.detections
                ]

            annotated = draw_detections(
                image,
                display_detections
            )

            self.photo = ImageTk.PhotoImage(annotated)

            self.video.configure(
                image=self.photo,
                text=""
            )

            del image
            del annotated

        except Exception as error:

            print("[VISION ERROR]", repr(error), flush=True)

            self.status.configure(
                text=f"Vision error: {error}",
                fg="#ff5555"
            )

            self.close()
            return

        if not self.closed:
            self.root.after(
                GUI_UPDATE_MS,
                self.capture_loop
            )

    # -----------------------------
    # CONVERSATION
    # -----------------------------

    def current_vision_answer(self):

        with self.data_lock:
            detections = [
                dict(item) for item in self.detections
            ]
            description = self.scene_description

        if not detections:
            return (
                "I am not detecting any recognized objects "
                "in my current camera view."
            )

        counts = {}

        for item in detections:
            name = item["name"]
            counts[name] = counts.get(name, 0) + 1

        objects = []

        for name, count in counts.items():
            if count == 1:
                objects.append(f"one {name}")
            else:
                objects.append(f"{count} {name}s")

        object_text = ", ".join(objects)

        return (
            f"I currently detect {object_text}. "
            f"{description}"
        )

    def recent_memory_answer(self):

        with self.data_lock:
            observations = self.memory.recent_observations(5)

        if not observations:
            return "I haven't saved any camera observations yet."

        response = "Here are some things I remember seeing. "

        for observation in observations:

            description = observation.get(
                "description",
                "Something was observed."
            )

            timestamp = observation.get("time", "")

            response += description

            if timestamp:
                try:
                    recorded = datetime.fromisoformat(
                        timestamp
                    ).astimezone()

                    response += (
                        " Recorded on "
                        + recorded.strftime("%B %d at %I:%M %p")
                        + ". "
                    )
                except ValueError:
                    response += ". "

        return response

    def search_memory(self, object_name):

        with self.data_lock:
            observations = self.memory.object_history(object_name)

        if not observations:
            return (
                f"I don't have any saved memories of "
                f"a {object_name}."
            )

        latest = observations[-1]

        try:
            recorded = datetime.fromisoformat(
                latest["time"]
            ).astimezone().strftime("%B %d at %I:%M %p")
        except (ValueError, KeyError):
            recorded = "an unknown time"

        return (
            f"Yes. I remember seeing a {object_name}. "
            f"I have {len(observations)} saved observations "
            f"containing it. The latest was recorded on {recorded}. "
            f"This does not mean I see it right now."
        )

    def answer(self, question):

        lower = question.lower().strip()

        if not lower:
            return "I didn't hear a question."

        if lower in ("hello", "hi", "hey"):
            return "Hello. I am KIRO. My vision and memory systems are online."

        if "who are you" in lower:
            return (
                "I am KIRO, your robotic assistant. "
                "I can recognize objects, remember observations "
                "and answer questions about my camera."
            )

        if "what can you do" in lower:
            return (
                "I can see recognized objects through my camera, "
                "track them and save observations in my memory. "
                "I can also speak with you."
            )

        # CURRENT CAMERA VIEW
        if (
            "what do you see" in lower
            or "what can you see" in lower
            or "what am i looking at" in lower
            or "what do you see right now" in lower
        ):
            return self.current_vision_answer()

        if lower in (
            "what did you see",
            "show recent memories",
            "show recent observations",
            "what have you seen",
            "what did you see before"
        ):
            return self.recent_memory_answer()

        # CURRENT OBJECT CHECK
        if lower.startswith("do you see ") or lower.startswith("can you see "):

            if lower.startswith("do you see "):
                object_name = lower[len("do you see "):]
            else:
                object_name = lower[len("can you see "):]

            object_name = object_name.strip(" ?.!")

            for prefix in ("a ", "an ", "the "):
                if object_name.startswith(prefix):
                    object_name = object_name[len(prefix):]

            with self.data_lock:
                visible_names = [
                    item["name"].lower()
                    for item in self.detections
                ]

            if object_name in visible_names:
                return f"Yes. I currently detect a {object_name}."

            return f"No. I don't currently detect a {object_name}."

        # PAST MEMORY CHECK
        if lower.startswith("did you see "):

            object_name = lower[len("did you see "):].strip(" ?.!")

            if object_name:
                return self.search_memory(object_name)

        if lower.startswith("have you seen "):

            object_name = lower[len("have you seen "):].strip(" ?.!")

            if object_name:
                return self.search_memory(object_name)

        if lower.startswith("search memory for "):

            object_name = lower[len("search memory for "):].strip(" ?.!")

            if object_name:
                return self.search_memory(object_name)

        if "memory summary" in lower or "memory status" in lower:

            with self.data_lock:
                return self.memory.summary()

        if "time" in lower:

            current_time = datetime.now().astimezone()

            return (
                "The current time is "
                + current_time.strftime("%I:%M %p")
            )

        return (
            "I don't know how to answer that yet. "
            "Try asking what I see, what I remember, "
            "or whether I can see a particular object."
        )

    def conversation_loop(self):

        print("\n" + "=" * 48)
        print("KIRO CONVERSATION READY")
        print("Ask KIRO questions in this terminal.")
        print("Type help for commands or exit to stop.")
        print("=" * 48 + "\n")

        self.say("Hello. I am KIRO. My vision, memory and conversation systems are online.")

        while not self.closed:

            try:
                question = input("\nYOU: ").strip()

            except (EOFError, KeyboardInterrupt):
                print("\n[KIRO] Conversation input stopped.")
                break

            if self.closed:
                break

            if question.lower() in ("exit", "quit", "shutdown"):

                print("[KIRO] Shutdown requested.")

                self.root.after(0, self.close)
                break

            if question.lower() == "help":

                print("""
KIRO COMMANDS:

hello
who are you
what can you do

what do you see
what do you see right now
do you see bottle
can you see person

what did you see
show recent memories
did you see bottle
have you seen person
search memory for bottle

memory summary
what time is it
exit
""")
                continue

            response = self.answer(question)
            self.say(response)

    def say(self, message):

        if self.closed:
            return

        print(f"\nKIRO: {message}\n", flush=True)

        try:
            self.voice.speak(message)
        except Exception as error:
            print("[VOICE ERROR]", repr(error), flush=True)

    # -----------------------------
    # SAFE SHUTDOWN
    # -----------------------------

    def cleanup_camera(self):

        if self.camera is not None:

            try:
                self.camera.stop()
            except Exception:
                pass

            try:
                self.camera.close()
            except Exception:
                pass

            self.camera = None

            print("[CAMERA] Closed safely", flush=True)

    def close(self):

        if self.closed:
            return

        self.closed = True

        print("[SYSTEM] Stopping KIRO...", flush=True)

        try:
            self.stop_button.configure(state="disabled")
        except tk.TclError:
            pass

        self.cleanup_camera()

        try:
            self.voice.shutdown()
        except Exception as error:
            print("[VOICE SHUTDOWN ERROR]", repr(error), flush=True)

        self.model = None

        print("[SYSTEM] KIRO closed", flush=True)
        print("[SAFETY] No motors activated", flush=True)

        try:
            self.root.destroy()
        except tk.TclError:
            pass


if __name__ == "__main__":

    print("[SYSTEM] KIRO 3.0 starting...", flush=True)

    root = tk.Tk()
    app = KiroVision(root)

    root.mainloop()
