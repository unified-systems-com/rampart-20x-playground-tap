"""The Coalfire page, its walk-through page, the whitepaper examples and the two configurations
(`specs/spec-rampart_20x_playground-coalfire.md`). Bundle and record tests: they read the files only."""

from __future__ import annotations

import json
import tomllib
from collections import Counter
from pathlib import Path
from typing import Any

import pytest
from tap_plugin.rampart_20x_playground.tests._pins import assert_pinned

PACKAGE_ROOT = Path(__file__).resolve().parents[1]
GRIFT = PACKAGE_ROOT / "grift"
CC = "compliance_core__"
C = "computing_core__"
CF = "coalfire_vdr__"
ACTION = "coalfire_vdr:coalfire_eval"
PAPER = "coalfire-paper"
WHITEPAPER = "https://cdn.coalfire.com/prod/resources/Whitepapers/White-Paper-Coalfire-PAIN-Rating_2026-9-30.pdf"
KEYS = ("a", "b", "c", "d", "d-reclassified")
BUNDLES = ("coalfire_examples", "coalfire_sample_stamps", "coalfire_page", "coalfire_finding_page", "coalfire_eval_schedule")


def _batch(name: str) -> dict[str, Any]:
    (batch,) = json.loads((GRIFT / name).read_text(encoding="utf-8"))["batches"]
    return batch


def _of(batch: dict[str, Any], entity_type: str) -> list[dict[str, Any]]:
    return [n for n in batch["nodes"] if n["entity"]["entity_type"] == entity_type]


def _edges(batch: dict[str, Any], edge_type: str) -> list[tuple[str, str]]:
    return [(e["edge"]["from_entity_id"], e["edge"]["to_entity_id"]) for e in batch["edges"] if e["edge"]["edge_type"] == edge_type]


def _record(name: str) -> dict[str, Any]:
    return json.loads((PACKAGE_ROOT / "boot" / f"{name}.boot.json").read_text(encoding="utf-8"))


def _configurations(record: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return {c["name"]: c for c in record["configurations"] if c.get("action") == ACTION}


PLAYGROUND = "Coalfire VDR evaluations"
PAPER_CONFIG = "Coalfire whitepaper inputs (not for use)"
#: Amazon's ALAS advisories, the one fallback issuer both configurations name (owner ruling 2026-12-18).
ALAS_FALLBACK = ["CSAF:https://alas.aws.amazon.com"]


class TestExamples:
    batch = _batch("coalfire-examples.grift.json")

    @pytest.mark.spec("req-rampart-20x-playground-coalfire-examples-1")
    def test_five_findings_each_joined_to_its_vulnerability_component_and_host(self) -> None:
        findings = _of(self.batch, CC + "compliance_finding")
        assert [f["node"]["source_key"] for f in findings] == [f"paper-example-{k}" for k in KEYS]
        assert {f["node"]["source"] for f in findings} == {PAPER} and {f["node"]["status"] for f in findings} == {"open"}
        ids = {t: {n["entity"]["entity_id"] for n in _of(self.batch, t)} for t in (CC + "compliance_vulnerability", C + "host", C + "package")}
        assert [len(v) for v in ids.values()] == [5, 5, 5]
        for finding in findings:
            fid = finding["entity"]["entity_id"]
            assert [b for a, b in _edges(self.batch, "CONCERNS_COMPLIANCE_VULNERABILITY__compliance_core") if a == fid][0] in ids[CC + "compliance_vulnerability"]
            assert [a for a, b in _edges(self.batch, "CARRIES_COMPLIANCE_FINDING__compliance_core") if b == fid][0] in ids[C + "package"]
            assert [b for a, b in _edges(self.batch, "FOUND_ON_COMPLIANCE_TARGET__compliance_core") if a == fid][0] in ids[C + "host"]

    @pytest.mark.spec("req-rampart-20x-playground-coalfire-examples-2")
    def test_the_stamps_carry_the_whitepapers_inputs_and_point_at_their_hosts(self) -> None:
        def by_key(model: str, field: str) -> dict[str, str]:
            return {n["node"]["stamp_key"].removeprefix("example-"): n["node"][field] for n in _of(self.batch, CF + model)}

        assert by_key("coalfire_criticality", "level") == {"a": "high", "c": "low", "d": "moderate", "d-reclassified": "high"}
        assert by_key("environmental_metrics", "metrics") == {
            "a": "CR:L/IR:L/AR:L",
            "c": "CR:L/IR:L/AR:L/MAV:L/MPR:H/MC:L/MI:L/MA:L",
            "d": "CR:M",
            "d-reclassified": "CR:M",
        }
        assert by_key("agency_scope", "scope") == {"a": "more_than_one", "d-reclassified": "more_than_one"}
        stamps = [n for t in ("coalfire_criticality", "environmental_metrics", "agency_scope") for n in _of(self.batch, CF + t)]
        assert {n["node"]["source"] for n in stamps} == {PAPER}
        assert all(n["node"].get("basis") or n["node"].get("rationale") for n in stamps)
        hosts = {n["node"]["stable_id"].removeprefix("coalfire-paper-example-"): n["entity"]["entity_id"] for n in _of(self.batch, C + "host")}
        stamped = dict(_edges(self.batch, "STAMPS_HOST__coalfire_vdr"))
        assert len(stamped) == len(stamps) == 10
        for stamp in stamps:
            assert stamped[stamp["entity"]["entity_id"]] == hosts[stamp["node"]["stamp_key"].removeprefix("example-")]
        assert "b" in hosts and "example-b" not in {n["node"]["stamp_key"] for n in stamps}

    @pytest.mark.spec("req-rampart-20x-playground-coalfire-examples-2")
    def test_the_vectors_are_the_two_the_spec_names(self) -> None:
        vectors = [n["node"]["cvss_vector"] for n in _of(self.batch, CC + "compliance_vulnerability")]
        assert vectors[:3] == ["CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H"] * 3
        assert vectors[3:] == ["CVSS:3.1/AV:N/AC:L/PR:L/UI:N/S:U/C:L/I:L/A:L"] * 2
        assert {n["node"]["cvss_version"] for n in _of(self.batch, CC + "compliance_vulnerability")} == {"3.1"}

    @pytest.mark.spec("req-rampart-20x-playground-coalfire-examples-4")
    def test_every_example_says_it_is_one(self) -> None:
        for n in self.batch["nodes"]:
            if n["entity"]["entity_type"].startswith(CF):
                continue
            if n["entity"]["entity_type"] == CC + "compliance_vulnerability":
                assert n["node"]["title"].endswith("(fictional)") and n["node"]["vuln_id"].startswith("CVE-2099-")
            else:
                assert "paper example" in n["entity"]["name"].lower().replace("-", " "), n["entity"]["name"]
        for finding in _of(self.batch, CC + "compliance_finding"):
            assert finding["node"]["summary"].startswith("Paper says: ") and "whitepaper" in finding["node"]["description"]

    @pytest.mark.spec("req-rampart-20x-playground-coalfire-examples-5")
    def test_the_components_carry_the_engineering_team_and_the_hosts_none(self) -> None:
        memo = _batch("stackarmor-examples.grift.json")
        (team,) = {n["entity"]["dimensions"]["team.responsible"] for n in _of(memo, C + "package")}
        assert {n["entity"]["dimensions"].get("team.responsible") for n in _of(self.batch, C + "package")} == {team}
        assert {n["entity"]["dimensions"].get("team.responsible") for n in _of(self.batch, C + "host")} == {None}


class TestConfigurations:
    @pytest.mark.spec("req-rampart-20x-playground-coalfire-configurations-1")
    def test_both_are_declared_alike_in_both_records(self) -> None:
        demo, codespace = _configurations(_record("demo")), _configurations(_record("codespace"))
        assert demo == codespace and sorted(demo) == sorted([PLAYGROUND, PAPER_CONFIG])
        assert demo[PLAYGROUND]["settings"] == {"default_n_rating": "N4", "unstated_agency_scope": "more_than_one", "cvss_fallback_sources": ALAS_FALLBACK}
        assert demo[PAPER_CONFIG]["settings"] == {"default_n_rating": "N3", "unstated_agency_scope": "one", "cvss_fallback_sources": ALAS_FALLBACK}
        assert all(c["enabled"] is True and "secret" not in c and "secret_ref" not in c for c in demo.values())

    @pytest.mark.spec("req-rampart-20x-playground-coalfire-configurations-2")
    def test_only_the_playgrounds_configuration_is_scheduled(self) -> None:
        configs = _configurations(_record("demo"))
        batch = _batch("coalfire-eval-schedule.grift.json")
        (schedule,) = batch["nodes"]
        assert schedule["node"]["cron_expression"] == "20 * * * *" and schedule["node"]["enabled"] is True
        assert _edges(batch, "SCHEDULED_TARGET") == [(schedule["entity"]["entity_id"], configs[PLAYGROUND]["entity_id"])]
        paper = configs[PAPER_CONFIG]["entity_id"]
        for path in GRIFT.glob("*.grift.json"):
            for b in json.loads(path.read_text(encoding="utf-8"))["batches"]:
                assert paper not in [e["edge"]["to_entity_id"] for e in b.get("edges", []) if e["edge"]["edge_type"] == "SCHEDULED_TARGET"]

    @pytest.mark.spec("req-rampart-20x-playground-coalfire-configurations-3")
    def test_the_whitepapers_configuration_says_it_is_not_for_use(self) -> None:
        paper = _configurations(_record("demo"))[PAPER_CONFIG]
        assert "not for use" in paper["name"] and "whitepaper" in paper["description"] and "N4" in paper["description"]
        assert "never scheduled" in paper["note"]
        (examples,) = [n for n in _of(_batch("coalfire-page.grift.json"), "panel") if n["node"]["slug"] == "playground-coalfire-examples"]
        assert "N4" in examples["node"]["description"] and "whitepaper's own inputs" in examples["node"]["description"]

    @pytest.mark.spec("req-rampart-20x-playground-coalfire-configurations-4")
    def test_demo_and_codespace_only_and_pinned(self) -> None:
        manifest = tomllib.loads((PACKAGE_ROOT / "tap-plugin.toml").read_text(encoding="utf-8"))
        assert "coalfire_vdr" not in [d["slug"] for d in manifest["depends_on"]]
        assert [b for b in manifest["grift"] if b.startswith("coalfire_")] == list(BUNDLES)
        demo, codespace, ci = _record("demo"), _record("codespace"), _record("ci")
        assert assert_pinned(demo, "coalfire_vdr") == assert_pinned(codespace, "coalfire_vdr")
        for record in (demo, codespace):
            slugs = [p["slug"] for p in record["install"]["plugins"]]
            assert slugs.index("fedramp_20x_vdr") < slugs.index("coalfire_vdr") < slugs.index("rampart_20x_playground")
            steps = [s["plugin"] for s in record["population"]["steps"] if "plugin" in s]
            assert steps.index("fedramp_20x_vdr") < steps.index("coalfire_vdr") < steps.index("rampart_20x_playground")
        assert "coalfire_vdr" not in [p["slug"] for p in ci["install"]["plugins"]]
        assert not set(BUNDLES) & {s.get("bundle") for s in ci["population"]["steps"]}


class TestPage:
    batch = _batch("coalfire-page.grift.json")

    def _panels(self) -> dict[str, dict[str, Any]]:
        return {n["node"]["slug"]: n for n in _of(self.batch, "panel")}

    def _search_of(self, slug: str) -> dict[str, Any]:
        panel = self._panels()[slug]["entity"]["entity_id"]
        (target,) = [b for a, b in _edges(self.batch, "USES_SEARCH") if a == panel]
        (search,) = [n for n in _of(self.batch, "search") if n["entity"]["entity_id"] == target]
        return search["node"]

    @pytest.mark.spec("req-rampart-20x-playground-page-coalfire-1")
    def test_the_page_names_seven_panels_and_uses_each(self) -> None:
        (page,) = _of(self.batch, "page")
        assert page["node"]["slug"] == "/playground/coalfire"
        named = [row["panel-id"] for column in page["node"]["layout"]["columns"].values() for row in column["rows"].values()]
        panels = self._panels()
        assert sorted(named) == sorted(panels) and len(named) == 7
        used = {b for a, b in _edges(self.batch, "USES_PANEL") if a == page["entity"]["entity_id"]}
        assert used == {n["entity"]["entity_id"] for n in panels.values()}
        assert named[0] == "playground-coalfire-intro" and named[-1] == "playground-coalfire-method"

    @pytest.mark.spec("req-rampart-20x-playground-page-coalfire-2")
    def test_every_data_panel_reads_one_coalfire_search(self) -> None:
        data = [slug for slug, n in self._panels().items() if "text_panel" not in n["node"]["view"]]
        assert len(data) == 5
        runners = Counter(self._search_of(slug)["definition"]["runner_key"] for slug in data)
        assert runners == Counter(
            {
                "tap_plugin.coalfire_vdr.searches.pain:coalfire-summary": 2,
                "tap_plugin.coalfire_vdr.searches.pain:coalfire-pain": 2,
                "tap_plugin.coalfire_vdr.searches.pain:coalfire-assets": 1,
            }
        )
        assert {n["node"]["search_type"] for n in _of(self.batch, "search")} == {"module"}
        assert len(_edges(self.batch, "USES_SEARCH")) == 5

    @pytest.mark.spec("req-rampart-20x-playground-page-coalfire-3")
    def test_each_search_names_its_configuration_and_only_the_examples_the_whitepapers(self) -> None:
        configs = {c["entity_id"]: name for name, c in _configurations(_record("demo")).items()}
        for slug in ("playground-coalfire-dist", "playground-coalfire-missing", "playground-coalfire-findings", "playground-coalfire-assets"):
            props = self._search_of(slug)["input_schema"]["properties"]
            assert configs[props["configuration_id"]["default"]] == PLAYGROUND, slug
        examples = self._search_of("playground-coalfire-examples")["input_schema"]["properties"]
        assert configs[examples["configuration_id"]["default"]] == PAPER_CONFIG
        assert examples["finding_source"]["default"] == PAPER
        for slug in ("playground-coalfire-dist", "playground-coalfire-missing", "playground-coalfire-findings", "playground-coalfire-examples"):
            assert self._search_of(slug)["input_schema"]["properties"]["fedramp_class"]["default"] == "c"
        assert self._search_of("playground-coalfire-dist")["input_schema"]["properties"]["view"]["default"] == "by_pain"
        assert self._search_of("playground-coalfire-missing")["input_schema"]["properties"]["view"]["default"] == "by_missing"

    @pytest.mark.spec("req-rampart-20x-playground-page-coalfire-4")
    def test_it_nests_under_vdr_implementations_after_stackarmor(self) -> None:
        (page,) = _of(self.batch, "page")
        (section,) = _of(_batch("vdr-implementations.grift.json"), "page")
        assert _edges(self.batch, "NESTS_UNDER") == [(page["entity"]["entity_id"], section["entity"]["entity_id"])]
        (stackarmor,) = _of(_batch("stackarmor-page.grift.json"), "page")
        assert stackarmor["node"]["nav_weight"] > page["node"]["nav_weight"] > 0

    @pytest.mark.spec("req-rampart-20x-playground-page-coalfire-5")
    def test_the_whitepaper_is_linked_and_only_two_panels_are_prose(self) -> None:
        panels = self._panels()
        assert WHITEPAPER in panels["playground-coalfire-intro"]["node"]["config"]["text"]
        assert sorted(slug for slug, n in panels.items() if "text_panel" in n["node"]["view"]) == ["playground-coalfire-intro", "playground-coalfire-method"]

    @pytest.mark.spec("req-rampart-20x-playground-page-coalfire-6")
    def test_a_row_opens_the_walk_through_under_its_own_configuration(self) -> None:
        (walk,) = _of(_batch("coalfire-finding-page.grift.json"), "page")
        for slug in ("playground-coalfire-examples", "playground-coalfire-findings"):
            template = self._panels()[slug]["node"]["config"]["row_url_template"]
            path, _, query = template.partition("?")
            assert path == walk["node"]["slug"]
            assert query == "finding_id={finding_id}&component_id={component_id}&owner_id={owner_id}&configuration_id={configuration_id}"


class TestFindingPage:
    batch = _batch("coalfire-finding-page.grift.json")

    @pytest.mark.spec("req-rampart-20x-playground-page-coalfire-finding-1")
    def test_one_hidden_page_with_the_breakdown_above_the_walk_through(self) -> None:
        (page,) = _of(self.batch, "page")
        assert page["node"]["slug"] == "/playground/coalfire/finding" and page["node"]["discoverable"] is False
        named = [row["panel-id"] for column in page["node"]["layout"]["columns"].values() for row in column["rows"].values()]
        panels = {n["node"]["slug"]: n for n in _of(self.batch, "panel")}
        assert named == ["playground-coalfire-finding-breakdown", "playground-coalfire-finding-walk"] == list(panels)
        assert [panels[s]["node"]["config"]["part"] for s in named] == ["breakdown", "walkthrough"]
        assert {n["node"]["view"] for n in panels.values()} == {"coalfire_vdr/panels/finding.html"}
        assert sorted(b for a, b in _edges(self.batch, "USES_PANEL")) == sorted(n["entity"]["entity_id"] for n in panels.values())

    @pytest.mark.spec("req-rampart-20x-playground-page-coalfire-finding-2")
    def test_both_panels_read_the_one_search_with_the_six_inputs(self) -> None:
        (search,) = _of(self.batch, "search")
        assert search["node"]["definition"] == {"runner_key": "tap_plugin.coalfire_vdr.searches.finding:coalfire-finding"}
        props = search["node"]["input_schema"]["properties"]
        assert sorted(props) == ["component_id", "configuration_id", "container_id", "fedramp_class", "finding_id", "owner_id"]
        configs = {c["entity_id"]: name for name, c in _configurations(_record("demo")).items()}
        assert configs[props["configuration_id"]["default"]] == PLAYGROUND and props["fedramp_class"]["default"] == "c"
        assert {b for a, b in _edges(self.batch, "USES_SEARCH")} == {search["entity"]["entity_id"]} and len(_edges(self.batch, "USES_SEARCH")) == 2

    @pytest.mark.spec("req-rampart-20x-playground-page-coalfire-finding-3")
    def test_data_only(self) -> None:
        assert {n["entity"]["entity_type"] for n in self.batch["nodes"]} == {"page", "panel", "search"}
        assert not [n for n in _of(self.batch, "panel") if "text_panel" in n["node"]["view"]]
        assert {n["node"]["search_type"] for n in _of(self.batch, "search")} == {"module"}


class TestPins:
    @pytest.mark.spec("req-rampart-20x-playground-coalfire-configurations-4")
    def test_every_plugin_in_every_record_is_pinned_from_the_organisations_repositories(self) -> None:
        for name in ("demo", "codespace", "ci"):
            record = _record(name)
            for entry in record["install"]["plugins"]:
                if entry["slug"] == "rampart_20x_playground" and "commit" not in entry["source"]:
                    continue  # the demo and ci records name their own release by tag: its commit cannot be in its own tree
                assert_pinned(record, entry["slug"])

    @pytest.mark.spec("req-rampart-20x-playground-coalfire-configurations-4")
    @pytest.mark.parametrize(
        "change",
        [{"url": "https://github.com/someone-else/coalfire-vdr-tap"}, {"rev": "main"}, {"commit": "abc123"}, {"credential": "x"}, {"type": "path"}],
    )
    def test_the_pin_check_refuses_another_origin_a_branch_and_a_short_commit(self, change: dict[str, str]) -> None:
        record = json.loads(json.dumps(_record("demo")))
        next(p for p in record["install"]["plugins"] if p["slug"] == "coalfire_vdr")["source"].update(change)
        with pytest.raises(AssertionError):
            assert_pinned(record, "coalfire_vdr")


class TestSampleStamps:
    batch = _batch("coalfire-sample-stamps.grift.json")
    STAMPS = ("coalfire_criticality", "environmental_metrics", "agency_scope")

    def _stamps(self) -> list[dict[str, Any]]:
        return [n for t in self.STAMPS for n in _of(self.batch, CF + t)]

    @pytest.mark.spec("req-rampart-20x-playground-coalfire-sample-stamps-1")
    def test_three_assets_of_the_mock_inventory_are_stamped(self) -> None:
        inventory = {}
        for name in ("mock-inventory.grift.json", "inventory-entities.grift.json", "application-flow.grift.json", "inventory-software.grift.json"):
            for batch in json.loads((GRIFT / name).read_text(encoding="utf-8"))["batches"]:
                for n in batch["nodes"]:
                    if "entity_id" in n["entity"]:
                        inventory[n["entity"]["entity_id"]] = n["entity"]
        targets = {}
        for edge_type, kind in (("STAMPS_HOST__coalfire_vdr", C + "host"), ("STAMPS_PROGRAM__coalfire_vdr", C + "program")):
            for stamp, target in _edges(self.batch, edge_type):
                assert inventory[target]["entity_type"] == kind, inventory.get(target)
                targets[stamp] = inventory[target]["name"]
        assert sorted(set(targets.values())) == ["git-serious web image", "tap-web", "tap-web (web task b)"]
        assert sorted(targets) == sorted(n["entity"]["entity_id"] for n in self._stamps()) and len(targets) == 6
        by_asset = Counter(targets[n["entity"]["entity_id"]] for n in _of(self.batch, CF + "coalfire_criticality"))
        assert by_asset == Counter({"git-serious web image": 1, "tap-web": 1, "tap-web (web task b)": 1})
        assert {n["node"]["level"] for n in _of(self.batch, CF + "coalfire_criticality")} == {"moderate", "high"}

    @pytest.mark.spec("req-rampart-20x-playground-coalfire-sample-stamps-2")
    def test_every_stamp_says_it_is_sample_data(self) -> None:
        for n in self._stamps():
            assert n["node"]["source"] == "playground-sample"
            assert (n["node"].get("basis") or n["node"].get("rationale")).startswith("Sample data: ")
            assert n["entity"]["dimensions"] == {"fedramp.rule": "vdr", "dcom": "design"}
        assert not {n["node"]["source"] for n in self._stamps()} & {PAPER}

    @pytest.mark.spec("req-rampart-20x-playground-coalfire-sample-stamps-3")
    def test_no_sample_asset_states_an_agency_scope(self) -> None:
        """The owner ruled that N3 is used for nothing because no offering is single-tenant: no sample asset says one agency."""
        assert _of(self.batch, CF + "agency_scope") == []
        for n in self._stamps():
            assert "scope" not in n["node"]
            assert "agency" not in (n["node"].get("basis") or n["node"].get("rationale"))
