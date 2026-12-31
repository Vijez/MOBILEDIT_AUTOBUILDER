import sys
import json
import onnx
from pathlib import Path
from collections import defaultdict, deque


def analyze_dependencies(model_path):
    model = onnx.load(model_path, load_external_data=False)
    graph = model.graph

    producers = {}
    consumers = defaultdict(list)

    for index, node in enumerate(graph.node):
        for output in node.output:
            producers[output] = index

        for input_name in node.input:
            consumers[input_name].append(index)

    edges = []

    for tensor, consumer_nodes in consumers.items():
        if tensor not in producers:
            continue

        producer = producers[tensor]

        for consumer in consumer_nodes:
            edges.append({
                "tensor": tensor,
                "producer": producer,
                "consumer": consumer
            })

    report = {
        "model": str(model_path),
        "nodes": len(graph.node),
        "edges": len(edges),
        "node_details": [],
        "dependencies": edges
    }

    for index, node in enumerate(graph.node):
        report["node_details"].append({
            "index": index,
            "name": node.name,
            "op_type": node.op_type,
            "inputs": list(node.input),
            "outputs": list(node.output)
        })

    output_dir = Path("reports")
    output_dir.mkdir(exist_ok=True)

    output_path = output_dir / "dependency_report.json"
    output_path.write_text(
        json.dumps(report, indent=2),
        encoding="utf-8"
    )

    print("========== DEPENDENCY GRAPH v0.3.1 ==========")
    print("Nodes:", report["nodes"])
    print("Dependency edges:", report["edges"])
    print("Report:", output_path)

    return report


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python dependency_analyzer.py MODEL.onnx")
        raise SystemExit(1)

    analyze_dependencies(sys.argv[1])
