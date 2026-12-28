
"""
KIRO 5.1 - MegaPi Movement Controller

W/S = Forward / Backward
A/D = Turn left / Right
SPACE = Stop
I/K = Arm up / Down
J/L = Gripper open / Close
Q = Quit

Physical motor commands are disabled until hardware verification.
"""

import sys
import select
import termios
import tty
import time

import robot_config as config


# ================= SAFETY =================

DRY_RUN = True
ACTUATORS_ENABLED = False

SERIAL_PORT = "/dev/ttyUSB0"
BAUDRATE = 115200

# Hardware map supplied by you
RIGHT_TRACK = 2
LEFT_TRACK = 3
ARM = 4
GRIPPER = 1

# Simulated speeds
TRACK_SPEED = 30
ARM_SPEED = 20
GRIPPER_SPEED = 15


class KiroDrive:

    def __init__(self):
        self.running = True
        self.current_action = None
        self.last_command_time = 0

    def show_menu(self):
        print("\n================================")
        print("          KIRO 5.1")
        print("       MOVEMENT SYSTEM")
        print("================================")

        print("W/S : Forward / Backward")
        print("A/D : Turn left / Right")
        print("I/K : Arm up / Down")
        print("J/L : Gripper open / Close")
        print("SPACE : Stop")
        print("Q : Quit")

        print("--------------------------------")
        print("MegaPi:", SERIAL_PORT)
        print("Baud:", BAUDRATE)
        print("Right track:", RIGHT_TRACK)
        print("Left track:", LEFT_TRACK)
        print("Arm:", ARM)
        print("Gripper:", GRIPPER)
        print("--------------------------------")
        print("DRY RUN:", DRY_RUN)
        print("ACTUATORS ENABLED:", ACTUATORS_ENABLED)
        print("Physical movement is locked.")
        print("================================")

    def execute(self, action):

        if action == self.current_action:
            return

        self.current_action = action
        self.last_command_time = time.monotonic()

        print(f"\n[KIRO] {action}")

        if DRY_RUN or not ACTUATORS_ENABLED:
            print("[SIMULATION] No motor command transmitted.")
            return

        print("[SAFETY LOCK] Hardware verification required.")

    def handle_key(self, key):

        controls = {
            "w": "FORWARD",
            "s": "BACKWARD",
            "a": "TURN LEFT",
            "d": "TURN RIGHT",
            "i": "ARM UP",
            "k": "ARM DOWN",
            "j": "GRIPPER OPEN",
            "l": "GRIPPER CLOSE",
            " ": "STOP"
        }

        key = key.lower()

        if key == "q":
            self.execute("STOP")
            self.running = False
            return

        action = controls.get(key)

        if action:
            self.execute(action)

    def run(self):

        if not sys.stdin.isatty():
            print("Please run KIRO directly in a terminal.")
            return

        old_settings = termios.tcgetattr(sys.stdin)

        try:
            tty.setcbreak(sys.stdin.fileno())

            self.show_menu()
            print("\n[READY] Waiting for keyboard input...")

            while self.running:

                ready, _, _ = select.select(
                    [sys.stdin], [], [], 0.05
                )

                if ready:
                    key = sys.stdin.read(1)
                    self.handle_key(key)

        except KeyboardInterrupt:
            print("\n[KIRO] Emergency shutdown requested.")

        finally:
            self.execute("STOP")

            termios.tcsetattr(
                sys.stdin,
                termios.TCSADRAIN,
                old_settings
            )

            print("[KIRO] Controller closed.")


if __name__ == "__main__":
    KiroDrive().run()
