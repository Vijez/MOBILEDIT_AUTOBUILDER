from pathlib import Path
import re
import onnx
from collections import defaultdict, Counter

BLOCK_PATTERN = re.compile(r"model\.blocks\.(\d+)")


PATTERNS = {
    "qkv_projection": r"qkv|query|key|value",
    "qk_normalization": r"q_norm|k_norm|qnorm|knorm",
    "rope": r"rope|rotary|rot_pos",
    "attention": r"attention|scaled_dot_product|flash_attn|attn",
    "output_projection": r"attn\.proj|attention\.proj|out_proj",
    "residual": r"residual|skip|add",
    "mlp": r"\.mlp|feed_forward|feedforward|fc1|fc2"
}


def detect_attention(model_path):
    model = onnx.load(model_path, load_external_data=False)
    graph = model.graph

    results = defaultdict(lambda: {
        "components": defaultdict(list),
        "operators": Counter()
    })

    for node_index, node in enumerate(graph.node):
        names = " ".join(
            [node.name] + list(node.input) + list(node.output)
        ).lower()

        block_ids = {
            int(x) for x in BLOCK_PATTERN.findall(names)
        }

        if not block_ids:
            continue

        for block_id in block_ids:
            results[block_id]["operators"][node.op_type] += 1

            for component, pattern in PATTERNS.items():
                if re.search(pattern, names):
                    results[block_id]["components"][component].append({
                        "node_index": node_index,
                        "node_name": node.name,
                        "op_type": node.op_type
                    })

    report = {
        "model": model_path,
        "detected_blocks": len(results),
        "blocks": {}
    }

    for block_id, data in sorted(results.items()):
        report["blocks"][str(block_id)] = {
            "components": {
                key: value
                for key, value in data["components"].items()
            },
            "operators": dict(data["operators"])
        }

    output_dir = Path("reports")
    output_dir.mkdir(exist_ok=True)
    output_path = output_dir / "attention_report.json"
    output_path.write_text(
        __import__("json").dumps(report, indent=2),
        encoding="utf-8"
    )

    print("Report saved:", output_path)
    print("========== ATTENTION DETECTOR v0.3 ==========")
    print("Detected blocks:", report["detected_blocks"])

    for block_id, data in report["blocks"].items():
        print("\nBLOCK", block_id)
        for component, nodes in data["components"].items():
            print(" ", component, ":", len(nodes))

    return report


if __name__ == "__main__":
    import sys

    if len(sys.argv) != 2:
        print("Usage: python attention_detector.py MODEL.onnx")
        raise SystemExit(1)

    detect_attention(sys.argv[1])
