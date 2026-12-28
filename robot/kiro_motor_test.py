
#!/usr/bin/env python3

"""
KIRO 6.3 - MegaPi Motor Test

1 = Right track (encoder slot 2)
2 = Left track  (encoder slot 3)
3 = Arm          (encoder slot 4)
4 = Claw         (DC motor port 1)

S = Stop all
Q = Quit
"""

import time
import robot_config as config
from megapi import MegaPi

USB_PORT = config.MEGAPI_PORT

RIGHT_TRACK = 2
LEFT_TRACK = 3
ARM = 4
CLAW = 1

TRACK_SPEED = 30
ARM_SPEED = 30
CLAW_SPEED = 30

TEST_DURATION = 0.25

bot = None


def motors_ready():
    return config.ACTUATORS_ENABLED and not config.DRY_RUN


def encoder_test(name, slot, speed):
    print(f"\n[TEST] {name}")

    if not motors_ready():
        print("[LOCKED] Hardware output is disabled in robot_config.py.")
        return

    bot.encoderMotorRun(slot, speed)
    time.sleep(TEST_DURATION)
    bot.encoderMotorRun(slot, 0)

    print(f"[STOPPED] {name}")


def dc_test(name, port, speed):
    print(f"\n[TEST] {name}")

    if not motors_ready():
        print("[LOCKED] Hardware output is disabled in robot_config.py.")
        return

    bot.motorRun(port, speed)
    time.sleep(TEST_DURATION)
    bot.motorRun(port, 0)

    print(f"[STOPPED] {name}")


def stop_all():
    print("\n[STOP REQUESTED]")

    if not motors_ready():
        print("[LOCKED] No motor commands sent.")
        return

    bot.encoderMotorRun(RIGHT_TRACK, 0)
    bot.encoderMotorRun(LEFT_TRACK, 0)
    bot.encoderMotorRun(ARM, 0)
    bot.motorRun(CLAW, 0)


def main():
    global bot

    print("================================")
    print("       KIRO 6.3 MOTOR TEST")
    print("================================")
    print("1 - Right track")
    print("2 - Left track")
    print("3 - Arm")
    print("4 - Claw")
    print("S - Stop all")
    print("Q - Quit")
    print("================================")

    print("Hardware enabled:", motors_ready())

    try:
        bot = MegaPi()
        bot.start(USB_PORT)

        print("\n[CONNECTED] MegaPi:", USB_PORT)

        while True:
            choice = input("\nSelect motor: ").strip().lower()

            if choice == "1":
                encoder_test(
                    "Right track",
                    RIGHT_TRACK,
                    TRACK_SPEED
                )

            elif choice == "2":
                encoder_test(
                    "Left track",
                    LEFT_TRACK,
                    TRACK_SPEED
                )

            elif choice == "3":
                encoder_test(
                    "Arm",
                    ARM,
                    ARM_SPEED
                )

            elif choice == "4":
                dc_test(
                    "Claw",
                    CLAW,
                    CLAW_SPEED
                )

            elif choice == "s":
                stop_all()

            elif choice == "q":
                stop_all()
                break

            else:
                print("Invalid selection. Enter 1, 2, 3, 4, S or Q.")

    except KeyboardInterrupt:
        print("\n[KIRO] Interrupted.")

    finally:
        if bot is not None:
            try:
                stop_all()
            except Exception as error:
                print("[STOP WARNING]", error)

        print("[KIRO] Test finished.")


if __name__ == "__main__":
    main()
