"""Every seeded program names the node that runs it (computing_core v0.13.0, `req-computing-core-program-identity`).

A `computing_core__program` is a running instance keyed `(runs_on, program_name, path, entry)`. `runs_on` is the
canonical reference of its runner: `{"type": ..., "key": {...}}` as JSON with sorted keys, compact separators and
non-ASCII kept, the key holding exactly the runner type's natural-key entries. These checks run on the bundle files
alone, so they hold without computing_core installed.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

PACKAGE_ROOT = Path(__file__).resolve().parents[1]
GRIFT = PACKAGE_ROOT / "grift"
PROGRAM_FILES = ("inventory-entities.grift.json", "stackarmor-examples.grift.json")
RUNS_PROGRAM = "RUNS_PROGRAM__computing_core"
OPERATING_SYSTEM = "computing_core__operating_system"

# The natural-key entries of each runner type the seeds use, as their owning plugins declare them
# (aws_core v0.10.1, computing_core v0.13.0).
RUNNER_KEYS: dict[str, tuple[str, ...]] = {
    "aws_core__aws_ecs_container": ("container_arn",),
    "aws_core__aws_rds_instance": ("db_instance_arn",),
    "aws_core__aws_ec2_instance": ("instance_id",),
    "computing_core__host": ("dimension:tap.computing.host_type", "stable_id"),
    "computing_core__program": ("entry", "path", "program_name", "runs_on"),
}


def _canonical(entity_type: str, key: dict[str, Any]) -> str:
    return json.dumps({"type": entity_type, "key": key}, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def _all() -> tuple[dict[str, dict], list[dict]]:
    nodes: dict[str, dict] = {}
    edges: list[dict] = []
    for path in GRIFT.glob("*.grift.json"):
        for batch in json.loads(path.read_text(encoding="utf-8"))["batches"]:
            for node in batch.get("nodes", []):
                entity_id = node.get("entity", {}).get("entity_id")
                if entity_id:
                    nodes[entity_id] = node
            edges.extend(e["edge"] for e in batch.get("edges", []))
    return nodes, edges


def _key_of(node: dict) -> dict[str, Any]:
    entity_type = node["entity"]["entity_type"]
    key: dict[str, Any] = {}
    for entry in RUNNER_KEYS[entity_type]:
        if entry.startswith("dimension:"):
            key[entry] = node["entity"]["dimensions"][entry.removeprefix("dimension:")]
        else:
            key[entry] = node["node"][entry]
    return key


def _programs(nodes: dict[str, dict]) -> list[dict]:
    seeded = []
    for name in PROGRAM_FILES:
        for batch in json.loads((GRIFT / name).read_text(encoding="utf-8"))["batches"]:
            seeded += [n for n in batch.get("nodes", []) if n.get("entity", {}).get("entity_type") == "computing_core__program"]
    return seeded


def test_every_program_names_its_immediate_runner_canonically() -> None:
    nodes, edges = _all()
    programs = _programs(nodes)
    assert len(programs) == 13
    for program in programs:
        node = program["node"]
        entity_id = program["entity"]["entity_id"]
        assert node["program_name"] and isinstance(node["path"], str) and node["entry"] == "", program["entity"]["name"]
        runners = [
            nodes[e["from_entity_id"]]
            for e in edges
            if e["edge_type"] == RUNS_PROGRAM and e.get("to_entity_id") == entity_id
            and nodes[e["from_entity_id"]]["entity"]["entity_type"] != OPERATING_SYSTEM
        ]
        assert len(runners) == 1, program["entity"]["name"]
        (runner,) = runners
        expected = _canonical(runner["entity"]["entity_type"], _key_of(runner))
        assert node["runs_on"] == expected, program["entity"]["name"]
        # Canonical form: re-serialising the parsed reference gives the same string.
        parsed = json.loads(node["runs_on"])
        assert _canonical(parsed["type"], parsed["key"]) == node["runs_on"]


def test_two_web_tasks_run_two_distinct_gunicorn_instances() -> None:
    """One program name under two runners is two programs (`req-computing-core-program-identity-1`)."""
    nodes, _ = _all()
    gunicorns = [p for p in _programs(nodes) if p["node"]["program_name"] == "gunicorn"]
    keys = {_canonical("computing_core__program", _key_of(p)) for p in gunicorns}
    assert len(gunicorns) == 2 and len(keys) == 2
