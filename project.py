"""Thin on-demand projection entry: one frozen project -> execution CSVs.

Reuses the publication projection and CSV exporter without touching the old
holdout selection/profile guards. Inputs are pinned by the build queue.
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import Counter
from pathlib import Path

REPO = Path(__file__).resolve().parent / "publication"
sys.path.insert(0, str(REPO / "graph-migration"))
sys.path.insert(0, str(REPO))

from projection.d1_typed_projection import D1TypedProjection, VERSION  # noqa: E402
from models import NormalizedGraph  # noqa: E402
from exporters.csv_exporter import CsvExporter  # noqa: E402


def digest(path: Path) -> str:
    import hashlib

    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--csv", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()

    source = Path(args.csv)
    out = Path(args.out)
    if out.exists():
        raise FileExistsError("Never overwrite a projection: " + str(out))

    projector = D1TypedProjection()
    with source.open(encoding="utf-8-sig", newline="") as stream:
        graph = projector.project(csv.DictReader(stream))

    execution = NormalizedGraph()
    for node in graph.nodes.values():
        if node.properties["query_eligible"]:
            execution.add_node(node)
    signatures = set()
    rel_types = Counter()
    for edge in graph.edges:
        if edge.properties["query_eligible"]:
            if edge.source_node_uid not in execution.nodes or edge.target_node_uid not in execution.nodes:
                raise ValueError("Eligible edge has missing endpoint")
            execution.add_edge(edge)
            signatures.add(
                (
                    execution.nodes[edge.source_node_uid].label,
                    edge.rel_type,
                    edge.properties["service_rel_type"],
                    execution.nodes[edge.target_node_uid].label,
                )
            )
            rel_types[edge.rel_type] += 1

    out.mkdir(parents=True)
    CsvExporter().export(execution, out / "execution_csv")
    receipt = {
        "projection_version": VERSION,
        "source": str(source),
        "source_sha256": digest(source),
        "nodes": len(execution.nodes),
        "edges": len(execution.edges),
        "typed_signatures": len(signatures),
        "rel_types": dict(rel_types),
        "execution_csv": {
            name: digest(out / "execution_csv" / name) for name in ("nodes.csv", "edges.csv")
        },
        "model_calls": 0,
        "database_calls": 0,
    }
    (out / "projection_receipt.json").write_text(json.dumps(receipt, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(receipt, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
