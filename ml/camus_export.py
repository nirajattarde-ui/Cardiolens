import os
import subprocess
import sys
import time
import numpy as np

def export(name):
    import onnxruntime as ort
    import torch
    from camus_nets import build
    from camus_train import load, prepare
    path = f"ml/models/camus_{name}.onnx"
    model = build(name, pretrained=False)
    model.load_state_dict(torch.load(f"ml/models/camus_{name}.pt", weights_only=True, map_location="cpu"))
    model.eval()
    x = prepare(load("test")[0][:1]).contiguous()
    torch.onnx.export(model, (x,), path, input_names=["image"], output_names=["mask"], external_data=False)
    session = ort.InferenceSession(path, providers=["CPUExecutionProvider"])
    new = session.run(None, {"image": x.numpy()})[0].argmax(1)
    with torch.no_grad():
        old = model(x).argmax(1).numpy()
    print(f"{name}: same pixels after conversion {(new == old).mean() * 100:.2f}%")

def measure(name):
    import onnxruntime as ort
    import psutil
    process = psutil.Process()
    start_memory = process.memory_info().rss
    path = f"ml/models/camus_{name}.onnx"
    options = ort.SessionOptions()
    options.intra_op_num_threads = 1
    options.enable_cpu_mem_arena = False
    session = ort.InferenceSession(path, options, providers=["CPUExecutionProvider"])
    x = np.zeros((1, 3, 256, 256), np.float32)
    session.run(None, {"image": x})
    start = time.time()
    for _ in range(4):
        session.run(None, {"image": x})
    seconds = time.time() - start
    info = process.memory_info()
    extra = (getattr(info, "peak_wset", info.rss) - start_memory) / 1e6
    print(f"{name}: file {os.path.getsize(path) / 1e6:.0f} MB  extra memory {extra:.0f} MB  "
          f"time for 4 images {seconds:.1f} s")

if __name__ == "__main__":
    if len(sys.argv) == 3:
        measure(sys.argv[2])
    else:
        for name in ["unet", "segformer"]:
            export(name)
            subprocess.run([sys.executable, __file__, "measure", name], check=True)