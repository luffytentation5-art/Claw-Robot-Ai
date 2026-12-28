import time
import numpy as np
import onnxruntime as ort

MODEL = "models/yolo26n.onnx"

print("[AI] Creating ONNX session...")

options = ort.SessionOptions()
options.intra_op_num_threads = 2
options.inter_op_num_threads = 1
options.execution_mode = ort.ExecutionMode.ORT_SEQUENTIAL

session = ort.InferenceSession(
    MODEL,
    sess_options=options,
    providers=["CPUExecutionProvider"]
)

print("[SUCCESS] Model loaded")
print("[DEVICE]", session.get_providers())

input_name = session.get_inputs()[0].name

image = np.zeros(
    (1, 3, 320, 320),
    dtype=np.float32
)

print("[TEST] Running 200 inference cycles...")

start = time.perf_counter()

for i in range(200):
    outputs = session.run(None, {input_name: image})

    if (i + 1) % 20 == 0:
        elapsed = time.perf_counter() - start
        print(f"[AI] {i + 1}/200 | {elapsed:.1f}s")

print("[SUCCESS] All 200 inference cycles completed")
print("[SAFETY] No robot actuators were activated.")
