import time
from picamera2 import Picamera2

camera = Picamera2()

try:
    camera.configure(
        camera.create_video_configuration(
            main={"size": (640, 480)}
        )
    )

    camera.start()
    print("[SUCCESS] Camera started")

    time.sleep(2)

    for i in range(120):
        frame = camera.capture_array("main")
        del frame

        if (i + 1) % 10 == 0:
            print(f"[CAMERA] {i + 1}/120 frames captured")

        time.sleep(0.25)

    print("[SUCCESS] All 120 frames captured")

finally:
    camera.stop()
    camera.close()
    print("[CAMERA] Closed safely")
