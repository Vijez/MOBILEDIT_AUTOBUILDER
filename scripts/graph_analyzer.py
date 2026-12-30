import sys
import re
import json
from pathlib import Path
from collections import Counter, defaultdict

import onnx


PATTERN = re.compile(r"model\.blocks\.(\d+)")


def analyze(path):
    path = Path(path)

    if not path.is_file():
        raise FileNotFoundError(f"Model not found: {path}")

    model = onnx.load(str(path), load_external_data=False)
    graph = model.graph

    ops = Counter(node.op_type for node in graph.node)
    blocks = defaultdict(lambda: {
        "nodes": 0,
        "operators": Counter(),
        "initializers": 0
    })

    # Detect block IDs from nodes
    for node in graph.node:
        names = list(node.input) + list(node.output) + [node.name]
        found = set()

        for name in names:
            found.update(int(x) for x in PATTERN.findall(name))

        for block_id in found:
            blocks[block_id]["nodes"] += 1
            blocks[block_id]["operators"][node.op_type] += 1

    # Detect block IDs from initializer names
    for initializer in graph.initializer:
        for match in PATTERN.findall(initializer.name):
            blocks[int(match)]["initializers"] += 1

    block_ids = sorted(blocks)

    # Tensor shape metadata
    def tensor_info(value):
        tensor_type = value.type.tensor_type
        shape = []

        if tensor_type.HasField("shape"):
            for dim in tensor_type.shape.dim:
                if dim.dim_param:
                    shape.append(dim.dim_param)
                elif dim.HasField("dim_value"):
                    shape.append(dim.dim_value)
                else:
                    shape.append(None)

        return {"name": value.name, "shape": shape}

    opset = [
        {"domain": item.domain, "version": item.version}
        for item in model.opset_import
    ]

    report = {
        "model": path.name,
        "nodes": len(graph.node),
        "initializers": len(graph.initializer),
        "operators": dict(ops),
        "opset": opset,
        "inputs": [tensor_info(x) for x in graph.input],
        "outputs": [tensor_info(x) for x in graph.output],
        "detected_block_count": len(block_ids),
        "block_ids": block_ids,
        "missing_block_ids": (
            sorted(set(range(block_ids[0], block_ids[-1] + 1)) - set(block_ids))
            if block_ids else []
        ),
        "blocks": {
            str(block_id): {
                "nodes": data["nodes"],
                "initializers": data["initializers"],
                "operators": dict(data["operators"])
            }
            for block_id, data in sorted(blocks.items())
        }
    }

    report_dir = Path("reports")
    report_dir.mkdir(parents=True, exist_ok=True)
    report_path = report_dir / "graph_report.json"

    report_path.write_text(
        json.dumps(report, indent=2),
        encoding="utf-8"
    )

    print("========== GRAPH INTELLIGENCE v0.2 ==========")
    print("Model:", path.name)
    print("Nodes:", report["nodes"])
    print("Initializers:", report["initializers"])
    print("Unique operators:", len(ops))
    print("Detected blocks:", len(block_ids))
    print("Block IDs:", block_ids)
    print("Missing block IDs:", report["missing_block_ids"])
    print("Report saved:", report_path)

    return report


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python scripts/graph_analyzer.py MODEL.onnx")
        sys.exit(1)

    try:
        analyze(sys.argv[1])
    except Exception as error:
        print("GRAPH ANALYZER ERROR:", error)
        sys.exit(1)
