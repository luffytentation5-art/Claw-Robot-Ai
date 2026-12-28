
"""
AI Ultimate 2.0
Main coordinator - safe diagnostic mode.

No motor commands are sent.
"""

import importlib.util
from pathlib import Path

import robot_config as config


def check_component(name, available):
    status = "AVAILABLE" if available else "NOT DETECTED"
    print(f"[{status}] {name}")


def main():
    print("=" * 48)
    print(f"       {config.ROBOT_NAME}")
    print("       CENTRAL CONTROL SYSTEM")
    print("=" * 48)

    print("\n[SAFETY]")
    print(f"Dry run: {config.DRY_RUN}")
    print(f"Actuators enabled: {config.ACTUATORS_ENABLED}")

    print("\n[CONTROLLER]")
    check_component(
        "MegaPi Python library",
        importlib.util.find_spec("megapi") is not None
    )

    check_component(
        "MegaPi USB connection",
        Path(config.MEGAPI_PORT).exists()
    )

    print("\n[CAMERA]")
    check_component(
        "Picamera2 library",
        importlib.util.find_spec("picamera2") is not None
    )

    print("\n[HARDWARE MAP]")

    for component, details in config.HARDWARE.items():
        print(
            f"{component}: "
            f"{details['type']} "
            f"(port {details['port']})"
        )

    print("\n[AI CONFIGURATION]")
    print(f"AI mode: {config.AI_MODE}")
    print(f"Local vision: {config.LOCAL_VISION_ENABLED}")
    print(f"Cloud AI: {config.CLOUD_AI_ENABLED}")

    print("\n[RESULT]")
    print("Diagnostic completed.")
    print("No motor commands were sent.")
    print("No motors were activated.")

    print("\n" + "=" * 48)


if __name__ == "__main__":
    main()
