import onnx
import re
from collections import Counter

def detect_blocks(model_path):
    model = onnx.load(model_path, load_external_data=False)

    blocks = Counter()

    for node in model.graph.node:
        names = list(node.input) + list(node.output) + [node.name]

        for name in names:
            for match in re.findall(
                r"model\.blocks\.(\d+)", name
            ):
                blocks[int(match)] += 1

    detected = sorted(blocks)

    print("========== BLOCK DETECTOR ==========")
    print("Detected block count:", len(detected))
    print("Block IDs:", detected)

    if detected:
        print("First block:", detected[0])
        print("Last block:", detected[-1])

    return detected

if __name__ == "__main__":
    import sys

    if len(sys.argv) != 2:
        print("Usage: python block_detector.py MODEL.onnx")
        raise SystemExit(1)

    detect_blocks(sys.argv[1])
