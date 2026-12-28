
import subprocess
import shutil
import threading


class KiroSound:
    def __init__(self, speed=155, volume=100):
        self.speed = speed
        self.volume = max(0, min(100, volume))
        self.process = None
        self.lock = threading.Lock()

        if shutil.which("espeak-ng") is None:
            raise RuntimeError(
                "espeak-ng is not installed. "
                "Run: sudo apt install espeak-ng"
            )

        print("[SOUND] KIRO sound system initialized")

    def speak(self, message):
        """Speak a message through the default audio output."""

        if not isinstance(message, str) or not message.strip():
            return

        self.stop()

        command = [
            "espeak-ng",
            "-s", str(self.speed),
            "-a", str(self.volume),
            message
        ]

        try:
            with self.lock:
                self.process = subprocess.Popen(command)

            print(f"[KIRO] {message}")

            self.process.wait()

        except Exception as error:
            print(f"[SOUND ERROR] {error}")

        finally:
            with self.lock:
                self.process = None

    def stop(self):
        """Stop current speech."""

        with self.lock:
            if self.process and self.process.poll() is None:
                self.process.terminate()
                self.process.wait()

            self.process = None

    def set_speed(self, speed):
        self.speed = max(80, min(250, int(speed)))

    def set_volume(self, volume):
        self.volume = max(0, min(200, int(volume)))

    def shutdown(self):
        self.stop()
        print("[SOUND] KIRO sound system stopped")


if __name__ == "__main__":
    kiro = KiroSound()

    try:
        kiro.speak("Hello. I am Kiro. My sound system is online.")
        kiro.speak("I can now speak through the screen.")

    finally:
        kiro.shutdown()
