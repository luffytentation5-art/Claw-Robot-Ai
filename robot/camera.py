"""
AI Ultimate 2.0
Camera module - photo capture only.
"""

from pathlib import Path
from picamera2 import Picamera2
import time

SAVE_FOLDER = Path.home() / "robot"


def capture_photo():
    SAVE_FOLDER.mkdir(parents=True, exist_ok=True)

    camera = Picamera2()

    try:
        camera.configure(
            camera.create_still_configuration(
                main={"size": (1296, 972)}
            )
        )

        camera.start()
        time.sleep(2)

        filename = SAVE_FOLDER / "latest_photo.jpg"
        camera.capture_file(str(filename))

        print(f"[SUCCESS] Photo saved: {filename}")

    finally:
        camera.stop()
        camera.close()


if __name__ == "__main__":
    capture_photo()