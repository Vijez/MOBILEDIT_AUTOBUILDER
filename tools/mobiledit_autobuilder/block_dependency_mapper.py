import sys
import re
import json
import onnx
from pathlib import Path
from collections import defaultdict

PATTERN = re.compile(r"model\.blocks\.(\d+)")


def get_blocks(node):
    # Identify a node using its own name and produced tensors.
    # Never inherit block identity from input tensors.
    names = [node.name] + list(node.output)
    return sorted({
        int(block_id)
        for name in names
        for block_id in PATTERN.findall(name)
    })


def map_dependencies(model_path):
    model = onnx.load(model_path, load_external_data=False)
    graph = model.graph

    producers = {}
    consumers = defaultdict(list)
    node_blocks = {}

    # Map initializer names to their transformer block IDs.
    initializer_blocks = {}
    for initializer in graph.initializer:
        ids = PATTERN.findall(initializer.name)
        if ids:
            initializer_blocks[initializer.name] = sorted(
                {int(block_id) for block_id in ids}
            )

    for index, node in enumerate(graph.node):
        blocks = set(get_blocks(node))

        # Inherit block identity only from exact initializer inputs.
        for input_name in node.input:
            blocks.update(initializer_blocks.get(input_name, []))

        node_blocks[index] = sorted(blocks)

        for output in node.output:
            producers[output] = index

        for input_name in node.input:
            consumers[input_name].append(index)

    edges = []

    for tensor, consumer_ids in consumers.items():
        if tensor not in producers:
            continue

        producer_id = producers[tensor]

        for consumer_id in consumer_ids:
            producer_blocks = node_blocks[producer_id]
            consumer_blocks = node_blocks[consumer_id]

            if not producer_blocks or not consumer_blocks:
                relation = "unknown"
            elif set(producer_blocks) & set(consumer_blocks):
                relation = "within_block"
            else:
                relation = "cross_block"

            edges.append({
                "tensor": tensor,
                "producer": producer_id,
                "consumer": consumer_id,
                "producer_blocks": producer_blocks,
                "consumer_blocks": consumer_blocks,
                "relation": relation
            })

    block_summary = defaultdict(lambda: {
        "nodes": 0,
        "internal_edges": 0,
        "cross_block_edges": 0
    })

    for blocks in node_blocks.values():
        for block_id in blocks:
            block_summary[block_id]["nodes"] += 1

    for edge in edges:
        for block_id in set(edge["producer_blocks"] + edge["consumer_blocks"]):
            if edge["relation"] == "within_block":
                block_summary[block_id]["internal_edges"] += 1
            elif edge["relation"] == "cross_block":
                block_summary[block_id]["cross_block_edges"] += 1

    report = {
        "model": str(model_path),
        "nodes": len(graph.node),
        "edges": len(edges),
        "block_count": len(block_summary),
        "blocks": {
            str(k): v for k, v in sorted(block_summary.items())
        },
        "dependencies": edges
    }

    output_dir = Path("reports")
    output_dir.mkdir(exist_ok=True)
    output_path = output_dir / "block_dependency_report.json"
    output_path.write_text(
        json.dumps(report, indent=2),
        encoding="utf-8"
    )

    print("========== BLOCK DEPENDENCY MAPPER v0.4 ==========")
    print("Nodes:", report["nodes"])
    print("Edges:", report["edges"])
    print("Detected blocks:", report["block_count"])
    print("Report:", output_path)

    return report


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python block_dependency_mapper.py MODEL.onnx")
        raise SystemExit(1)

    map_dependencies(sys.argv[1])
