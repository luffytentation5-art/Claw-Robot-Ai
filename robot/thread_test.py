import time
import numpy as np
import onnxruntime as ort

options = ort.SessionOptions()
options.intra_op_num_threads = 4
options.inter_op_num_threads = 1

print("[AI] Loading model with 4 threads...")

session = ort.InferenceSession(
    "models/yolo26n.onnx",
    sess_options=options,
    providers=["CPUExecutionProvider"]
)

print("[SUCCESS] Model loaded")

input_name = session.get_inputs()[0].name
image = np.zeros((1, 3, 320, 320), dtype=np.float32)

start = time.perf_counter()

for i in range(50):
    session.run(None, {input_name: image})

    if (i + 1) % 10 == 0:
        print(f"[AI] {i + 1}/50 completed")

print("[SUCCESS] All 50 cycles completed")
print("Time:", round(time.perf_counter() - start, 2), "seconds")
