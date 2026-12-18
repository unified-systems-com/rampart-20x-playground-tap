"""The VDR runs the demo and codespace records fire and schedule (`req-rampart-20x-playground-boot-8`).

These tests read JSON and TOML only. That the fires conclude, in order, with exposures to evaluate is checked
against a booted stack."""

from __future__ import annotations

import json
import tomllib
from importlib import resources
from pathlib import Path

import pytest

PACKAGE_ROOT = Path(__file__).resolve().parents[1]
GRIFT = PACKAGE_ROOT / "grift"
BOOT = PACKAGE_ROOT / "boot"
EXPOSURES_CONFIGURATION = "01a2282e-be66-76e7-a86e-938abc79e0cb"  # fedramp_20x_vdr's, plugin-seeded
STACKARMOR_CONFIGURATION = "01a22858-762f-7149-aab4-9e27434921ba"  # declared by the demo and codespace records
KEV_EPSS_CONFIGURATION = "01a28767-c1e3-7a7b-b3cc-b0dfd50681a3"  # declared by the demo and codespace records
SCHEDULES = {
    "vdr_exposures_schedule": ("vdr-exposures-schedule.grift.json", "50 * * * *", EXPOSURES_CONFIGURATION),
    "kev_epss_exploitability_schedule": ("kev-epss-exploitability-schedule.grift.json", "0 * * * *", KEV_EPSS_CONFIGURATION),
    "stackarmor_eval_schedule": ("stackarmor-eval-schedule.grift.json", "10 * * * *", STACKARMOR_CONFIGURATION),
}


def _record(name: str) -> dict:
    return json.loads((BOOT / f"{name}.boot.json").read_text(encoding="utf-8"))


def _manifest() -> dict:
    return tomllib.loads((PACKAGE_ROOT / "tap-plugin.toml").read_text(encoding="utf-8"))


@pytest.mark.spec("req-rampart-20x-playground-boot-8")
@pytest.mark.parametrize("name", ["demo", "codespace"])
def test_the_fires_run_exposures_then_stackarmor_after_every_seed(name: str) -> None:
    """No `fedramp_20x_vdr:vdr_max` fire: v0.6.0 removed that collector. The likely-exploitability action between the
    two is an action, which a boot record has no step to run, so its place in the order is its schedule's minute."""
    steps = _record(name)["population"]["steps"]
    fires = [(i, s) for i, s in enumerate(steps) if s["type"] == "fire-collector"]
    assert [(s["key"], s.get("configuration")) for _, s in fires] == [
        ("fedramp_20x_vdr:vdr_exposures", EXPOSURES_CONFIGURATION),
        ("stackarmor_vdr:stackarmor_eval", STACKARMOR_CONFIGURATION),
    ]
    last_seed = max(i for i, s in enumerate(steps) if s["type"] == "seed-plugin")
    assert all(i > last_seed for i, _ in fires)
    assert all(s["enabled"] is True and s["run_mode"] == "full" for _, s in fires)


@pytest.mark.spec("req-rampart-20x-playground-boot-8")
@pytest.mark.parametrize("name", ["demo", "codespace"])
def test_each_target_configuration_is_seeded_or_declared_by_the_record(name: str) -> None:
    """req-tap-cares-runconfig-seed-guard-3: a profile that seeds a schedule seeds or declares its target."""
    record = _record(name)
    seeds = {(s["plugin"], s.get("bundle")) for s in record["population"]["steps"] if s["type"] == "seed-plugin"}
    # Every playground bundle, both schedules included, and every fedramp_20x_vdr bundle, run_configuration included.
    assert ("rampart_20x_playground", None) in seeds and ("fedramp_20x_vdr", None) in seeds
    (declared,) = [c for c in record["configurations"] if c["entity_id"] == STACKARMOR_CONFIGURATION]
    assert declared["collector"] == "stackarmor_vdr:stackarmor_eval" and declared["enabled"] is True
    assert EXPOSURES_CONFIGURATION not in {c["entity_id"] for c in record["configurations"]}  # the plugin seeds it


@pytest.mark.spec("req-rampart-20x-playground-boot-8")
@pytest.mark.parametrize("name", ["demo", "codespace"])
def test_one_exploitability_configuration_states_both_thresholds_and_stackarmor_states_neither(name: str) -> None:
    record = _record(name)
    declared = [c for c in record["configurations"] if c.get("action") == "fedramp_20x_vdr:kev_epss_exploitability"]
    (kev_epss,) = declared  # the action allows one configuration per grid
    assert kev_epss["entity_id"] == KEV_EPSS_CONFIGURATION and kev_epss["enabled"] is True
    assert kev_epss["settings"] == {"epss_irv": 0.20, "epss_non_irv": 0.55}
    (stackarmor,) = [c for c in record["configurations"] if c["entity_id"] == STACKARMOR_CONFIGURATION]
    assert not {"epss_irv", "epss_non_irv"} & set(stackarmor["settings"])  # removed in stackarmor_vdr 0.10.0


@pytest.mark.spec("req-rampart-20x-playground-boot-8")
@pytest.mark.parametrize("name", ["demo", "codespace"])
def test_both_coalfire_configurations_state_the_fallback_sources_and_name_alas(name: str) -> None:
    """coalfire_vdr 0.2.0 requires `cvss_fallback_sources` with no default; a record without it is refused at boot."""
    coalfire = [c for c in _record(name)["configurations"] if c.get("action") == "coalfire_vdr:coalfire_eval"]
    assert len(coalfire) == 2  # the playground's and the whitepaper's
    assert all(c["settings"]["cvss_fallback_sources"] == ["CSAF:https://alas.aws.amazon.com"] for c in coalfire)


@pytest.mark.spec("req-rampart-20x-playground-boot-8")
def test_the_hourly_order_is_exposures_then_exploitability_then_stackarmor() -> None:
    """Minutes 50, 0 and 10: each run reads what the one before it wrote in the same hour's pass."""
    minutes = {b: int(cron.split()[0]) for b, (_path, cron, _target) in SCHEDULES.items()}
    after_exposures = {b: (m - minutes["vdr_exposures_schedule"]) % 60 for b, m in minutes.items()}
    assert sorted(after_exposures, key=after_exposures.get) == [
        "vdr_exposures_schedule", "kev_epss_exploitability_schedule", "stackarmor_eval_schedule",
    ]


@pytest.mark.spec("req-rampart-20x-playground-boot-8")
@pytest.mark.parametrize("name", ["demo", "codespace", "ci"])
def test_no_record_or_bundle_names_the_removed_vdr_max(name: str) -> None:
    record = _record(name)
    assert not [s for s in record["population"]["steps"] if "vdr_max" in (s.get("key", "") + s.get("bundle", ""))]
    assert not [b for b in _manifest()["grift"] if "vdr_max" in b]
    assert not list(GRIFT.glob("vdr-max*"))


@pytest.mark.spec("req-rampart-20x-playground-boot-8")
@pytest.mark.parametrize("bundle", sorted(SCHEDULES))
def test_one_hourly_schedule_per_bundle_targets_its_configuration(bundle: str) -> None:
    path, cron, target = SCHEDULES[bundle]
    assert _manifest()["grift"][bundle] == f"grift/{path}"
    (batch,) = json.loads((GRIFT / path).read_text(encoding="utf-8"))["batches"]
    (node,) = batch["nodes"]
    assert node["entity"]["entity_type"] == "schedule"
    assert node["node"]["cron_expression"] == cron and node["node"]["enabled"] is True
    assert node["node"]["max_active_runs"] == 1
    (edge,) = batch["edges"]
    assert edge["edge"]["edge_type"] == "SCHEDULED_TARGET"
    assert (edge["edge"]["from_entity_id"], edge["edge"]["to_entity_id"]) == (node["entity"]["entity_id"], target)


@pytest.mark.spec("req-rampart-20x-playground-boot-8")
def test_the_ci_record_fires_nothing_and_seeds_neither_schedule() -> None:
    steps = _record("ci")["population"]["steps"]
    assert not [s for s in steps if s["type"] == "fire-collector"]
    assert not {s.get("bundle") for s in steps} & set(SCHEDULES)


@pytest.mark.spec("req-rampart-20x-playground-boot-8")
def test_the_exposures_configuration_is_fedramp_20x_vdrs() -> None:
    """When fedramp_20x_vdr is installed, the id must be the configuration of its vdr_exposures collector."""
    try:
        seed = resources.files("tap_plugin.fedramp_20x_vdr").joinpath("grift/run-configuration.grift.json")
    except ModuleNotFoundError:
        pytest.skip("fedramp_20x_vdr is not installed")
    (batch,) = json.loads(seed.read_text(encoding="utf-8"))["batches"]
    configures = [e["edge"] for e in batch["edges"] if e["edge"]["from_entity_id"] == EXPOSURES_CONFIGURATION]
    assert [(e["edge_type"], e["to_key"]) for e in configures] == [
        ("CONFIGURES", {"entity_type": "collector", "key": {"collector_registry": "fedramp_20x_vdr:vdr_exposures"}})
    ]


@pytest.mark.spec("req-rampart-20x-playground-boot-9")
@pytest.mark.parametrize("name", ["demo", "codespace"])
def test_the_method_plugins_are_seeded_by_named_bundle_never_whole(name: str) -> None:
    """A step naming no bundle seeds every bundle the plugin declares, so a later release's new bundle would ride in."""
    seeds = [s for s in _record(name)["population"]["steps"] if s["type"] == "seed-plugin"]
    named = {
        plugin: [s.get("bundle") for s in seeds if s["plugin"] == plugin] for plugin in ("stackarmor_vdr", "coalfire_vdr")
    }
    # Each plugin's own data bundles, in manifest order. Both also declare an opt-in `pages` bundle (stackarmor_vdr
    # v0.10.0, coalfire_vdr v0.2.0), which the playground does not seed: it has its own pages.
    assert named == {
        "stackarmor_vdr": ["archetypes", "method_policy"],
        "coalfire_vdr": ["calibration", "effect_levels"],
    }
    assert all(s["enabled"] is True for s in seeds if s["plugin"] in named)
