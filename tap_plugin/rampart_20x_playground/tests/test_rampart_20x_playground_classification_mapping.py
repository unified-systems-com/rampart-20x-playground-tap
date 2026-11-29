"""The classification mapping bundle, read from the bundle as written (`req-rampart-20x-playground-classification-mapping-*`).
The four tables sit on the Data Classification page; its test file pins their placement.

These tests read JSON files only. What the runners return, and how the page looks, is checked against a booted stack."""

from __future__ import annotations

import json
import re
import uuid
from pathlib import Path

import pytest

PACKAGE_ROOT = Path(__file__).resolve().parents[1]
GRIFT = PACKAGE_ROOT / "grift"
FILE = "classification-mapping.grift.json"
TABLE = "tap_web/panels/table_panel.html"
RUNNER = "tap_plugin.compliance_core.searches.dimension_mapping:"
# The id fedramp_20x_vdr's coverage_snapshot collector hard-codes (COVERAGE_SUMMARY_SEARCH_ID). It must never differ.
SUMMARY_SEARCH_ID = "01a15b2f-df3b-7569-bf22-9ead3f816b84"
# The not-configurable run configuration fedramp_20x_vdr seeds for its coverage_snapshot collector
# (fedramp_20x_vdr grift/run-configuration.grift.json); a schedule targets a configuration, never a
# collector (req-tap-cares-runconfig-selection-1).
CONFIGURATION_ID = "01a222e8-7608-72a1-98b1-9ce290fb5872"
SUMMARY_FIELDS = {"label", "denominator", "mapped", "unmapped", "mapped_incorrectly", "no_rule", "percent_mapped"}
ENTITY_FIELDS = {"group", "label", "name", "found_text", "allowed_text"}


UUID_RE = re.compile(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}")


def _batch() -> dict:
    return json.loads((GRIFT / FILE).read_text(encoding="utf-8"))["batches"][0]


class TestClassificationMapping:
    def setup_method(self) -> None:
        self.batch = _batch()
        self.nodes = self.batch["nodes"]
        self.edges = self.batch["edges"]
        self.by_id = {n["entity"]["entity_id"]: n for n in self.nodes}
        self.searches = [n for n in self.nodes if n["entity"]["entity_type"] == "search"]
        self.panels = {n["node"]["slug"]: n for n in self.nodes if n["entity"]["entity_type"] == "panel"}

    def _search_of(self, panel: dict) -> dict:
        links = [
            e for e in self.edges
            if e["edge"]["edge_type"] == "USES_SEARCH" and e["edge"]["from_entity_id"] == panel["entity"]["entity_id"]
        ]
        assert len(links) == 1
        return self.by_id[links[0]["edge"]["to_entity_id"]]

    def test_the_summary_search_has_the_fixed_entity_id_the_collector_hard_codes(self) -> None:
        """`classification-mapping-10`."""
        summary = [s for s in self.searches if s["node"]["definition"]["runner_key"] == RUNNER + "dimension-mapping-summary"]
        assert [s["entity"]["entity_id"] for s in summary] == [SUMMARY_SEARCH_ID] == ["01a15b2f-df3b-7569-bf22-9ead3f816b84"]

    def test_four_module_searches_with_the_runners_and_status_defaults(self) -> None:
        assert len(self.searches) == 4
        assert all(s["node"]["search_type"] == "module" and s["node"]["root"] == "node" for s in self.searches)
        statuses = {}
        for s in self.searches:
            key = s["node"]["definition"]["runner_key"]
            status = s["node"]["input_schema"]["properties"].get("status", {}).get("default")
            statuses[s["entity"]["entity_id"]] = (key, status)
        assert statuses.pop(SUMMARY_SEARCH_ID) == (RUNNER + "dimension-mapping-summary", None)
        assert sorted(statuses.values()) == sorted(
            (RUNNER + "dimension-mapping-entities", st) for st in ("mapped_incorrectly", "unmapped", "mapped")
        )

    def test_the_mappings_default_is_identical_in_all_four_searches(self) -> None:
        """`classification-mapping-2`."""
        mappings = [json.dumps(s["node"]["input_schema"]["properties"]["mappings"]["default"], sort_keys=True) for s in self.searches]
        assert len(set(mappings)) == 1
        assert json.loads(mappings[0])

    def test_the_rulebook_is_groups_of_entity_types_and_stamps_only_what_is_approved(self) -> None:
        """`classification-mapping-11`: the nine groups George approved, grouped by inventory, crypto left out."""
        rows = self.searches[0]["node"]["input_schema"]["properties"]["mappings"]["default"]
        by_label = {}
        for row in rows:
            assert row["match"] == "all" and len(row["keys"]) == 1 and row["keys"][0]["key"] == "dataclass.action"
            by_label[row["label"]] = (set(row["entity_types"]), tuple(row["keys"][0]["allowed"]))
        assert list(by_label) == [
            "Data Flows", "Programs", "AWS Services", "Containers", "Packages", "Libraries", "Operating Systems",
            "Secrets", "Third-Party SaaS",
        ]
        assert by_label["Data Flows"] == ({"computing_core__application_flow"}, ("transmit",))
        assert by_label["Programs"] == ({"computing_core__program"}, ("process",))
        assert by_label["Containers"][1] == ("process", "store")
        assert by_label["Packages"] == ({"computing_core__package"}, ("process", "none"))
        assert by_label["Libraries"] == ({"computing_core__library"}, ("process", "none"))
        assert by_label["Operating Systems"] == ({"computing_core__operating_system"}, ("process",))
        assert by_label["Secrets"][1] == ("store",)
        assert by_label["AWS Services"][1] == by_label["Third-Party SaaS"][1] == ("store", "process", "transmit", "none")
        assert len(by_label["AWS Services"][0]) == 15
        all_types = [t for types, _ in by_label.values() for t in types]
        assert len(all_types) == len(set(all_types))  # a type is in one group
        assert "computing_core__crypto_provider" not in all_types
        for s in self.searches:
            props = s["node"]["input_schema"]["properties"]
            assert props["group_by"]["default"] == "inventory"
            assert props["exclude_groups"]["default"] == ["crypto"]
            assert "crypto" in s["node"]["description"] and "left out" in s["node"]["description"]
            assert "crypto" in props["exclude_groups"]["description"]

    def test_no_entity_id_is_named_in_a_search_other_than_its_own(self) -> None:
        """`classification-mapping-4`: the mapping names types, keys and values, never an entity id."""
        for s in self.searches:
            assert not UUID_RE.search(json.dumps(s["node"]["input_schema"]["properties"]["mappings"]["default"]))
            assert s["node"]["definition"].keys() == {"runner_key"}

    def test_one_hourly_schedule_targets_the_snapshot_collector(self) -> None:
        """`classification-mapping-5`."""
        schedules = [n for n in self.nodes if n["entity"]["entity_type"] == "schedule"]
        assert len(schedules) == 1
        node = schedules[0]["node"]
        assert node["enabled"] is True and node["cron_expression"] == "0 * * * *" and node["max_active_runs"] == 1
        targets = [e["edge"] for e in self.edges if e["edge"]["edge_type"] == "SCHEDULED_TARGET"]
        assert len(targets) == 1
        assert targets[0]["from_entity_id"] == schedules[0]["entity"]["entity_id"]
        assert targets[0]["to_entity_id"] == CONFIGURATION_ID

    def test_the_summary_headings_and_its_numbers_centred(self) -> None:
        """`page-data-classification-11`."""
        columns = self.panels["playground-classification-mapping-summary"]["node"]["config"]["columns"]
        assert [c["title"] for c in columns] == [
            "Category", "Total", "Mapped", "Unmapped", "Incorrect", "No Rule", "%",
        ]
        numeric = [c for c in columns if c["field"] in {"denominator", "mapped", "unmapped", "mapped_incorrectly", "no_rule", "percent_mapped"}]
        assert len(numeric) == 6 and all(c["align"] == "center" for c in numeric)

    def test_the_schedule_targets_the_vdr_coverage_snapshot_configuration(self) -> None:
        """fedramp_20x_vdr seeds the configuration; when it is installed, its seed must agree."""
        from importlib import resources

        try:
            seed = resources.files("tap_plugin.fedramp_20x_vdr").joinpath("grift/run-configuration.grift.json")
        except ModuleNotFoundError:
            pytest.skip("fedramp_20x_vdr is not installed")
        (batch,) = json.loads(seed.read_text(encoding="utf-8"))["batches"]
        assert CONFIGURATION_ID in [n["entity"]["entity_id"] for n in batch["nodes"]]
        # The configuration must be coverage_snapshot's, not merely some configuration vdr seeds.
        configures = [e["edge"] for e in batch["edges"] if e["edge"]["from_entity_id"] == CONFIGURATION_ID]
        assert [(e["edge_type"], e["to_key"]) for e in configures] == [
            ("CONFIGURES", {"entity_type": "collector", "key": {"collector_registry": "fedramp_20x_vdr:coverage_snapshot"}})
        ]

    def test_the_unmapped_table_omits_the_all_page_size_and_keeps_25_a_page(self) -> None:
        """`page-data-classification-11`."""
        config = self.panels["playground-classification-mapping-unmapped"]["node"]["config"]
        assert config["show_all_rows"] is False and config["default_page_size"] == 25
        assert all("show_all_rows" not in p["node"]["config"] for s, p in self.panels.items() if not s.endswith("unmapped"))

    def test_the_bundle_holds_no_page_and_four_table_panels(self) -> None:
        assert not [n for n in self.nodes if n["entity"]["entity_type"] == "page"]
        assert not [e for e in self.edges if e["edge"]["edge_type"] == "USES_PANEL"]
        assert [p["node"]["name"] for p in self.panels.values()] == ["Summary", "Mapped Incorrectly", "Unmapped", "Mapped"]
        assert all(p["node"]["view"] == TABLE for p in self.panels.values())

    def test_each_table_reads_its_own_search_and_names_only_returned_fields(self) -> None:
        """`page-data-classification-10`."""
        expected = {
            "Summary": ("dimension-mapping-summary", SUMMARY_FIELDS, None),
            "Mapped Incorrectly": ("dimension-mapping-entities", ENTITY_FIELDS | {"entity_type"}, "mapped_incorrectly"),
            "Unmapped": ("dimension-mapping-entities", ENTITY_FIELDS | {"entity_type"}, "unmapped"),
            "Mapped": ("dimension-mapping-entities", ENTITY_FIELDS | {"entity_type"}, "mapped"),
        }
        seen_searches = set()
        for panel in self.panels.values():
            if panel["node"]["view"] != TABLE:
                continue
            runner, fields, status = expected[panel["node"]["name"]]
            search = self._search_of(panel)
            seen_searches.add(search["entity"]["entity_id"])
            assert search["node"]["definition"]["runner_key"] == RUNNER + runner
            assert search["node"]["input_schema"]["properties"].get("status", {}).get("default") == status
            named = {c["field"] for c in panel["node"]["config"]["columns"]}
            assert named <= fields, named - fields
        assert seen_searches == {s["entity"]["entity_id"] for s in self.searches}

    def test_tables_are_striped_with_title_case_headings_and_the_entity_tables_link_filter_and_page(self) -> None:
        """`page-data-classification-10`."""
        for panel in self.panels.values():
            if panel["node"]["view"] != TABLE:
                continue
            config = panel["node"]["config"]
            assert config["striped"] is True
            for column in config["columns"]:
                assert column["title"] == column["title"].title(), column["title"]
                assert "align" not in column or column["align"] == "center"  # the default is left; numbers sit centred
            if panel["node"]["name"] == "Summary":
                continue
            assert config["quick_filter"] is True and config["default_page_size"] >= 1
            assert config["row_url_template"].startswith("/object/{entity_type}/")
            link = next(c for c in config["columns"] if c["field"] == "name")
            assert link["formatter"] == "link" and link["formatter_params"]["href_template"] == config["row_url_template"]

    def test_no_panel_carries_prose(self) -> None:
        """`page-data-classification-10`."""
        for panel in self.panels.values():
            assert "text" not in panel["node"]["config"] or panel["node"]["config"]["text"] == ""

    def test_ids_are_unique_version_7_uuids_except_the_fixed_summary_id(self) -> None:
        ids = [self.batch["batch_entity"]["entity_id"]]
        ids += [n["entity"]["entity_id"] for n in self.nodes] + [e["entity"]["entity_id"] for e in self.edges]
        assert len(ids) == len(set(ids))
        # The summary Search's id is the one collector-named id; it is version 7 too.
        assert all(uuid.UUID(i).version == 7 for i in ids)
        other: set[str] = set()
        for path in GRIFT.glob("*.grift.json"):
            if path.name == FILE:
                continue
            for batch in json.loads(path.read_text(encoding="utf-8"))["batches"]:
                other.add(batch["batch_entity"]["entity_id"])
                other |= {n["entity"]["entity_id"] for n in batch["nodes"] if "entity_id" in n["entity"]}
                other |= {e["entity"]["entity_id"] for e in batch["edges"] if "entity_id" in e["entity"]}
        assert not other & set(ids)
