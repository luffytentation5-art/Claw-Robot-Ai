
import time

from PIL import Image
from picamera2 import Picamera2

from vision import load_model, detect


TOTAL_CYCLES = 50

print("[KIRO TEST] Loading YOLO26...", flush=True)
model = load_model()

camera = Picamera2()

try:
    camera.configure(
        camera.create_video_configuration(
            main={"size": (640, 480)}
        )
    )

    camera.start()
    time.sleep(2)

    print(
        f"[TEST] Starting {TOTAL_CYCLES} combined cycles",
        flush=True
    )

    start_time = time.perf_counter()

    for i in range(TOTAL_CYCLES):
        request = camera.capture_request()

        try:
            frame = request.make_array("main").copy()
        finally:
            request.release()

        image = Image.fromarray(frame).convert("RGB")

        detections = detect(model, image)

        names = [item["name"] for item in detections]

        print(
            f"[AI] {i + 1}/{TOTAL_CYCLES} | Objects: {names}",
            flush=True
        )

        del frame
        del image
        del detections

    elapsed = time.perf_counter() - start_time

    print("[SUCCESS] All cycles completed!", flush=True)
    print(f"[TIME] {elapsed:.2f} seconds", flush=True)

finally:
    camera.stop()
    camera.close()

    print("[CAMERA] Closed safely", flush=True)
    print("[SAFETY] No motors activated", flush=True)
