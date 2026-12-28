
ROBOT_NAME = "KIRO"

ACTUATORS_ENABLED = False
DRY_RUN = True

MEGAPI_PORT = "/dev/ttyUSB0"
MEGAPI_BAUDRATE = 115200

HARDWARE = {
    "right_track": {
        "type": "encoder_motor",
        "port": 2
    },
    "left_track": {
        "type": "encoder_motor",
        "port": 3
    },
    "arm_vertical": {
        "type": "encoder_motor",
        "port": 4
    },
    "claw": {
        "type": "dc_or_stepper_unverified",
        "port": 1,
        "terminals": "first two pins"
    }
}

CAMERA_ENABLED = True
MICROPHONE_ENABLED = False
SPEAKER_ENABLED = False

AI_MODE = "hybrid"
LOCAL_VISION_ENABLED = True
CLOUD_AI_ENABLED = True
