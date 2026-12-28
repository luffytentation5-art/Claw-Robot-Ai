
"""
AI Ultimate 2.0
Local object detection with visual bounding boxes.

Camera: OV5647
Model: YOLO26 Nano ONNX
Safety: No motor commands.
"""

import time
from pathlib import Path

import numpy as np
import onnxruntime as ort
from PIL import Image, ImageDraw, ImageFont
from picamera2 import Picamera2


BASE_DIR = Path.home() / "robot"
MODEL_PATH = BASE_DIR / "models" / "yolo26n.onnx"

IMAGE_SIZE = 320
CONFIDENCE_THRESHOLD = 0.40

COCO_CLASSES = [
    "person", "bicycle", "car", "motorcycle", "airplane",
    "bus", "train", "truck", "boat", "traffic light",
    "fire hydrant", "stop sign", "parking meter", "bench",
    "bird", "cat", "dog", "horse", "sheep", "cow",
    "elephant", "bear", "zebra", "giraffe", "backpack",
    "umbrella", "handbag", "tie", "suitcase", "frisbee",
    "skis", "snowboard", "sports ball", "kite",
    "baseball bat", "baseball glove", "skateboard",
    "surfboard", "tennis racket", "bottle", "wine glass",
    "cup", "fork", "knife", "spoon", "bowl", "banana",
    "apple", "sandwich", "orange", "broccoli", "carrot",
    "hot dog", "pizza", "donut", "cake", "chair", "couch",
    "potted plant", "bed", "dining table", "toilet",
    "tv", "laptop", "mouse", "remote", "keyboard",
    "cell phone", "microwave", "oven", "toaster", "sink",
    "refrigerator", "book", "clock", "vase", "scissors",
    "teddy bear", "hair drier", "toothbrush"
]


def load_model():
    if not MODEL_PATH.exists():
        raise FileNotFoundError(MODEL_PATH)

    options = ort.SessionOptions()
    options.intra_op_num_threads = 2
    options.inter_op_num_threads = 1
    options.execution_mode = ort.ExecutionMode.ORT_SEQUENTIAL
    options.enable_cpu_mem_arena = False

    session = ort.InferenceSession(
        str(MODEL_PATH),
        sess_options=options,
        providers=["CPUExecutionProvider"]
    )

    print("[SUCCESS] YOLO26 model loaded")
    print("[DEVICE] CPUExecutionProvider")

    return session


def preprocess(image):
    original_width, original_height = image.size

    scale = min(
        IMAGE_SIZE / original_width,
        IMAGE_SIZE / original_height
    )

    new_width = round(original_width * scale)
    new_height = round(original_height * scale)

    resized = image.resize(
        (new_width, new_height),
        Image.Resampling.BILINEAR
    )

    canvas = Image.new(
        "RGB",
        (IMAGE_SIZE, IMAGE_SIZE),
        (114, 114, 114)
    )

    pad_x = (IMAGE_SIZE - new_width) // 2
    pad_y = (IMAGE_SIZE - new_height) // 2

    canvas.paste(resized, (pad_x, pad_y))

    array = np.asarray(canvas, dtype=np.float32) / 255.0
    tensor = np.transpose(array, (2, 0, 1))[None, ...]

    metadata = (
        original_width,
        original_height,
        scale,
        pad_x,
        pad_y
    )

    return tensor, metadata


def detect(session, image):
    tensor, metadata = preprocess(image)

    outputs = session.run(
        None,
        {session.get_inputs()[0].name: tensor}
    )

    predictions = outputs[0][0]

    width, height, scale, pad_x, pad_y = metadata
    detections = []

    for prediction in predictions:
        x1, y1, x2, y2, score, class_id = prediction

        if score < CONFIDENCE_THRESHOLD:
            continue

        class_id = int(class_id)

        if not 0 <= class_id < len(COCO_CLASSES):
            continue

        x1 = max(0, min(width, (x1 - pad_x) / scale))
        y1 = max(0, min(height, (y1 - pad_y) / scale))
        x2 = max(0, min(width, (x2 - pad_x) / scale))
        y2 = max(0, min(height, (y2 - pad_y) / scale))

        detections.append({
            "name": COCO_CLASSES[class_id],
            "confidence": float(score),
            "box": (int(x1), int(y1), int(x2), int(y2))
        })

    return detections


def annotate_image(image, detections):
    result = image.copy()
    draw = ImageDraw.Draw(result)

    try:
        font = ImageFont.truetype(
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            24
        )
    except OSError:
        font = ImageFont.load_default()

    for item in detections:
        x1, y1, x2, y2 = item["box"]

        label = (
            f"{item['name']} "
            f"{item['confidence']:.1%}"
        )

        draw.rectangle(
            (x1, y1, x2, y2),
            outline="lime",
            width=5
        )

        text_box = draw.textbbox((x1, y1), label, font=font)
        text_height = text_box[3] - text_box[1]

        label_y = max(0, y1 - text_height - 12)

        draw.rectangle(
            (x1, label_y, text_box[2] + 8, label_y + text_height + 8),
            fill="black"
        )

        draw.text(
            (x1 + 4, label_y + 4),
            label,
            fill="lime",
            font=font
        )

    return result


def main():
    print("=" * 45)
    print("AI ULTIMATE 2.0 - VISUAL DETECTION")
    print("=" * 45)

    session = load_model()
    camera = Picamera2()

    try:
        camera.configure(
            camera.create_still_configuration(
                main={"size": (1296, 972)}
            )
        )

        camera.start()
        time.sleep(2)

        print("[CAMERA] Capturing image...")

        image_array = camera.capture_array("main")
        image = Image.fromarray(image_array).convert("RGB")

        print("[AI] Detecting objects...")

        start = time.perf_counter()
        detections = detect(session, image)
        elapsed = time.perf_counter() - start

        print("\n[DETECTIONS]")

        if not detections:
            print("No objects detected.")

        for item in detections:
            print(
                f"{item['name']}: "
                f"{item['confidence']:.1%}"
            )

        annotated = annotate_image(image, detections)

        output_path = BASE_DIR / "detection_result.jpg"
        annotated.save(output_path, quality=95)

        print(f"\n[SUCCESS] Annotated image saved:")
        print(output_path)

        print(f"Inference time: {elapsed:.3f} seconds")
        print(f"Objects detected: {len(detections)}")

        print("\n[SAFETY]")
        print("Motors activated: NO")
        print("Robot movement: DISABLED")

    finally:
        camera.stop()
        camera.close()


if __name__ == "__main__":
    main()
