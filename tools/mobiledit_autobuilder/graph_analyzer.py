import onnx
import json
import os
import re
import sys
from collections import Counter

def analyze(path):
    print("Loading ONNX graph:", path)

    model = onnx.load(path, load_external_data=False)
    graph = model.graph

    ops = Counter(n.op_type for n in graph.node)

    blocks = {}
    for node in graph.node:
        names = " ".join(
            list(node.input) + list(node.output) + [node.name]
        )
        matches = re.findall(r"model\.blocks\.(\d+)", names)
        for block in matches:
            blocks.setdefault(int(block), 0)
            blocks[int(block)] += 1

    report = {
        "model": os.path.basename(path),
        "opset": [
            x.version for x in model.opset_import
        ],
        "nodes": len(graph.node),
        "initializers": len(graph.initializer),
        "inputs": [
            {"name": x.name,
             "shape": [
                 d.dim_value if d.dim_value else d.dim_param
                 for d in x.type.tensor_type.shape.dim
             ]}
            for x in graph.input
        ],
        "outputs": [x.name for x in graph.output],
        "operators": dict(ops),
        "detected_blocks": {
            str(k): v for k, v in sorted(blocks.items())
        }
    }

    os.makedirs("reports", exist_ok=True)

    with open("reports/graph_report.json", "w") as f:
        json.dump(report, f, indent=2)

    print("\n========== GRAPH REPORT ==========")
    print("Nodes:", report["nodes"])
    print("Initializers:", report["initializers"])
    print("Operators:", len(ops))
    print("Detected blocks:", len(blocks))
    print("Block IDs:", sorted(blocks))
    print("Report saved: reports/graph_report.json")

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python scripts/graph_analyzer.py MODEL.onnx")
        sys.exit(1)

    analyze(sys.argv[1])
