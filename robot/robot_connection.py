
import time
import threading
from megapi import MegaPi

PORT = "/dev/ttyUSB0"
TEST_PIN = 0
RESPONSE_TIMEOUT = 5

response_received = threading.Event()
response_value = None


def sensor_callback(value):
    global response_value
    response_value = value
    response_received.set()


def main():
    robot = MegaPi()

    print("=" * 45)
    print("       AI ULTIMATE 2.0")
    print("       MEGAPI COMMUNICATION TEST")
    print("=" * 45)

    try:
        print(f"\nOpening controller connection: {PORT}")

        robot.start(PORT)
        time.sleep(1)

        print("[CONNECTED] Serial reader started.")
        print("\nSending one read-only analog request...")
        print(f"Test pin: {TEST_PIN}")

        robot.analogRead(TEST_PIN, sensor_callback)

        if response_received.wait(RESPONSE_TIMEOUT):
            print("\n[SUCCESS] MegaPi returned a response!")
            print(f"Received value: {response_value}")
        else:
            print("\n[NO RESPONSE]")
            print("The serial port opened, but no sensor")
            print("response arrived within the timeout.")

    except Exception as error:
        print("\n[ERROR]")
        print(error)

    finally:
        try:
            robot.exiting = True
            time.sleep(0.2)
            robot.close()
            print("\n[DISCONNECTED] Serial connection closed.")
        except Exception as error:
            print(f"\nShutdown warning: {error}")


if __name__ == "__main__":
    main()
