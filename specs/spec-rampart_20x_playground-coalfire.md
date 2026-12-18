# Rampart 20x Playground Coalfire Page Specification

**The playground shows Coalfire's PAIN method beside StackArmor's: the whitepaper's worked examples stood up as data and rated with the whitepaper's own inputs, every open exposure on this system rated live by `coalfire_vdr`, and one exposure followed step by step.**

This is an extension of `spec-rampart_20x_playground-v0.md`. It adds two pages, five bundles, two run configurations in the demo and codespace records and one plugin in those records. It stores nothing derived: every figure comes from a `coalfire_vdr` Search run when the page loads. The method is Coalfire's whitepaper, *Coalfire's stance on Potential Agency Impact (PAIN) ratings* (September 2026): <https://cdn.coalfire.com/prod/resources/Whitepapers/White-Paper-Coalfire-PAIN-Rating_2026-9-30.pdf>.

## Requirements

| RID | Name | Status | Notes |
| --- | --- | :---: | --- |
| req-rampart-20x-playground-coalfire-examples | [Whitepaper Examples](#whitepaper-examples) | Proposed | The whitepaper's worked examples as data: a fictional vulnerability, asset, component and open finding each, and the stamps that state the whitepaper's inputs. |
| req-rampart-20x-playground-coalfire-configurations | [Two Configurations](#two-configurations) | Proposed | The playground's `coalfire_eval` configuration (N4), which runs hourly, and the whitepaper's (N3), which is read only by the examples table. |
| req-rampart-20x-playground-coalfire-sample-stamps | [Sample Stamps](#sample-stamps) | Proposed | Coalfire stamps on three assets of the mock inventory, so the page shows the method's range and not only the fallback level. |
| req-rampart-20x-playground-page-coalfire | [Coalfire Page](#coalfire-page) | Proposed | `/playground/coalfire`, under VDR Implementations. |
| req-rampart-20x-playground-page-coalfire-finding | [Coalfire Walk-Through Page](#coalfire-walk-through-page) | Proposed | `/playground/coalfire/finding`: one exposure, from the vulnerability to its level and deadline. |

### Whitepaper Examples
----
RID: `req-rampart-20x-playground-coalfire-examples`

Status: `Proposed`

`grift/coalfire-examples.grift.json` holds, for each of the whitepaper's examples A, B, C and D, and for D as reclassified: a fictional vulnerability (`CVE-2099-9001` to `CVE-2099-9005`) whose CVSS 3.1 vector is chosen to give the whitepaper's score, since the whitepaper prints scores and bands and no vectors; a fictional asset (a host) and component; an open finding (source `coalfire-paper`, key `paper-example-<k>`) that the component carries, that concerns the vulnerability and that was found on the asset; and the `coalfire_vdr` stamps on the asset that state the whitepaper's inputs. Example B has no stamp: it is the whitepaper's unclassified asset. The whitepaper's own result is written in each finding's `summary`.

Unlike the StackArmor memo examples, these findings concern a vulnerability, because the method rates an open exposure and an exposure needs one. They therefore also appear wherever open vulnerability findings appear: the Vulnerabilities page, the StackArmor findings table (as unclassified assets) and the VDR reports. Every name says it is a whitepaper example, and every vulnerability title ends `(fictional)`.

| Example | Criticality | Vector and stamp | Agencies | Whitepaper's result |
| --- | --- | --- | --- | --- |
| A | high | 9.8, with `CR:L/IR:L/AR:L`: 8.0, High band | more than one | Disruptive, N4 |
| B | none | 9.8, no stamp | none stated | the fallback level (the whitepaper's N3) |
| C | low | 9.8, with `CR:L/IR:L/AR:L/MAV:L/MPR:H/MC:L/MI:L/MA:L`: 2.7, Low band | none stated | Minimal, N1 |
| D | moderate | 6.3, with `CR:M`: 6.3, Medium band | none stated | Narrow, N2 |
| D, reclassified | high | the same | more than one | Disruptive, N4 |

| ACID | Title | Status | Description | Notes |
| --- | --- | :---: | --- | --- |
| req-rampart-20x-playground-coalfire-examples-1 | Five Findings | Proposed | The bundle holds five open findings with source `coalfire-paper`, five vulnerabilities, five hosts and five components, each finding joined to its vulnerability, component and host. | |
| req-rampart-20x-playground-coalfire-examples-2 | The Whitepaper's Inputs | Proposed | The stamps carry the criticality, Environmental fragment and agency scope of the table above, each pointing at its example's host; example B has none. | |
| req-rampart-20x-playground-coalfire-examples-3 | Same Result As The Whitepaper | Proposed | Under the whitepaper's configuration, `coalfire-pain` with `finding_source` `coalfire-paper` returns N4, N3, N1, N2 and N4 for A, B, C, D and D reclassified. | Checked against a booted stack; the bundle tests read the inputs only. The same vectors and stamps are tested in `coalfire_vdr`. |
| req-rampart-20x-playground-coalfire-examples-4 | Fictional Is Said | Proposed | Every example's name contains `paper example` or `Paper example`, every vulnerability title ends `(fictional)`, and each finding says which example it is. | |
| req-rampart-20x-playground-coalfire-examples-5 | Stamped Like The Inventory | Proposed | The components carry the Engineering `team.responsible`, as the memo examples' do, so the team guard holds; the hosts carry none. | The guard's count rises by five. |

### Two Configurations
----
RID: `req-rampart-20x-playground-coalfire-configurations`

Status: `Proposed`

`coalfire_vdr`'s `coalfire_eval` action has three required settings and no default, so the demo and codespace records declare its configurations. The third, `cvss_fallback_sources` (required from `coalfire_vdr` v0.2.0), is `["CSAF:https://alas.aws.amazon.com"]` in both (owner ruling 2026-12-18): when a vulnerability's own vector is not CVSS 3.0 or 3.1, Amazon's ALAS rating of the same CVE is scored where the grid holds one, and the exposure takes the level for a missing input where it does not.

- **Coalfire VDR evaluations**: `default_n_rating` `N4`, `unstated_agency_scope` `more_than_one`. The playground's own. N4 is the owner's choice (2026-12-11): the whitepaper's N3 is the level for an effect on one agency, and no offering here is single-tenant. `grift/coalfire-eval-schedule.grift.json` runs it hourly at minute 20, and the page's Searches read it.
- **Coalfire whitepaper inputs (not for use)**: `N3` and `one`. The whitepaper's own inputs, declared so the examples table can show the whitepaper's results. It is a reproduction of the whitepaper and not a setting to rate with. It is never scheduled and never run, so no stored evaluation carries it.

No boot step runs an action, so the first stored Coalfire evaluations appear at the schedule's first run. The pages compute on read and show levels from the first load; until that run, a row's stored level is empty.

| ACID | Title | Status | Description | Notes |
| --- | --- | :---: | --- | --- |
| req-rampart-20x-playground-coalfire-configurations-1 | Both Declared, In Both Records | Proposed | The demo and codespace records each declare the two configurations for `coalfire_vdr:coalfire_eval`, with the settings above and the same entity ids, and no secret. | |
| req-rampart-20x-playground-coalfire-configurations-2 | Only The Playground's Runs | Proposed | The schedule bundle holds one Schedule, hourly at minute 20, whose `SCHEDULED_TARGET` is the playground's configuration; nothing targets the whitepaper's. | |
| req-rampart-20x-playground-coalfire-configurations-3 | The Whitepaper's Says What It Is | Proposed | The whitepaper configuration's name and description say it is the whitepaper's inputs and not for use, and the examples table's description says the playground rates at N4. | Condition set by the coordinator on the owner's ruling that N3 is not used for anything. |
| req-rampart-20x-playground-coalfire-configurations-4 | Demo And Codespace Only | Proposed | Both records pin `coalfire_vdr` by a released tag and its commit, with no install credential, and seed it before the playground; the ci record installs neither it nor these bundles, and the manifest does not list it in `depends_on`. | As `stackarmor_vdr`. |

### Sample Stamps
----
RID: `req-rampart-20x-playground-coalfire-sample-stamps`

Status: `Proposed`

With no stamp on any real asset, every exposure but the whitepaper's examples takes the fallback level. The owner asked (2026-12-12) for stamps on a handful of sample assets, so the main table shows the method's range. `grift/coalfire-sample-stamps.grift.json` stamps three assets of the mock inventory. They are designed data (`dcom: design`), not a provider's judgment, and every basis and rationale begins `Sample data:`.

| Asset | Criticality | Environmental metrics |
| --- | --- | --- |
| `git-serious web image` (host) | moderate | `CR:H/IR:M/AR:M` |
| `tap-web` (program) | high | `CR:H/IR:H/AR:H` |
| `tap-web (web task b)` (program) | moderate | `CR:M/IR:M/AR:M` |

No sample asset states an agency scope. The owner ruled (2026-12-11) that N3 is used for nothing, because no offering is single-tenant; a sample asset stamped as serving one agency would contradict that, so every sample asset takes the playground's configuration, more than one agency. N3 therefore appears only in the whitepaper's Example B, under the whitepaper's own inputs. Against the captured findings, with the playground's configuration, the 193 open exposures rate N1, N2, N4 and N5; the exposures whose vulnerability has no CVSS 3.x vector take the fallback level, N4, whatever the stamps say.

| ACID | Title | Status | Description | Notes |
| --- | --- | :---: | --- | --- |
| req-rampart-20x-playground-coalfire-sample-stamps-1 | Three Assets | Proposed | The bundle holds six stamps on three assets of the mock inventory: a criticality and a set of Environmental metrics on each. | |
| req-rampart-20x-playground-coalfire-sample-stamps-2 | Sample Is Said | Proposed | Every stamp has source `playground-sample`, the dimension `dcom: design`, and a basis or rationale that begins `Sample data:`. | |
| req-rampart-20x-playground-coalfire-sample-stamps-3 | No Agency Scope | Proposed | The bundle holds no agency scope stamp. | The owner's ruling that N3 is used for nothing. |
| req-rampart-20x-playground-coalfire-sample-stamps-4 | The Range Appears | Proposed | Against a booted demo stack, `coalfire-summary` (`by_pain`) under the playground's configuration returns at least one exposure at each of N1, N2, N4 and N5, and none at N3. | Checked against a booted stack, not by the bundle tests. |

### Coalfire Page
----
RID: `req-rampart-20x-playground-page-coalfire`

Status: `Proposed`

`grift/coalfire-page.grift.json` seeds the page `/playground/coalfire`, seven panels and five Searches. Top to bottom: the introduction, with the whitepaper's address; the PAIN Distribution chart beside the table of what is missing; the whitepaper's examples; every open exposure; the stamped assets; the method in words.

| Panel | Type | Search |
| --- | --- | --- |
| PAIN Distribution | Bar chart | `coalfire-summary` (`by_pain`), the playground's configuration |
| What Is Missing | Table | `coalfire-summary` (`by_missing`), the playground's configuration |
| The Whitepaper's Examples | Table | `coalfire-pain`, `finding_source` `coalfire-paper`, the whitepaper's configuration |
| Findings | Table | `coalfire-pain`, the playground's configuration |
| Stamped Assets | Table | `coalfire-assets` |

Each Search states its configuration and the FedRAMP class (`c`, the class the whitepaper assumes) as defaults of its `input_schema`.

| ACID | Title | Status | Description | Notes |
| --- | --- | :---: | --- | --- |
| req-rampart-20x-playground-page-coalfire-1 | Page And Panels | Proposed | The page has slug `/playground/coalfire`, and every panel its layout names exists and is used by the page through `USES_PANEL`. | |
| req-rampart-20x-playground-page-coalfire-2 | Panels Read Searches | Proposed | Each data panel is bound by one `USES_SEARCH` edge to a Search that names a `coalfire_vdr` runner, and no panel computes a figure itself. | Projects are data. |
| req-rampart-20x-playground-page-coalfire-3 | Each Search Names Its Configuration | Proposed | Every Search's `input_schema` gives `configuration_id` a default that is one of the two declared configurations; only the examples Search names the whitepaper's, and it also limits its rows to `coalfire-paper`. | |
| req-rampart-20x-playground-page-coalfire-4 | Beside StackArmor | Proposed | The page nests (`NESTS_UNDER`) under `/playground/vdr-implementations` and has `nav_weight` 15, so it sorts after StackArmor (20). | |
| req-rampart-20x-playground-page-coalfire-5 | The Whitepaper Is Linked | Proposed | The introduction carries the whitepaper's address, and the only prose on the page is the two text panels. | |
| req-rampart-20x-playground-page-coalfire-6 | Rows Open The Walk-Through | Proposed | The examples and findings tables have a `row_url_template` that carries `finding_id`, `component_id`, `owner_id` and `configuration_id`, each a field of every row, so a row opens under the configuration it was rated with. | A row with no owner has no link. |

### Coalfire Walk-Through Page
----
RID: `req-rampart-20x-playground-page-coalfire-finding`

Status: `Proposed`

Route `/playground/coalfire/finding`, not listed in the navigation. Data only: `grift/coalfire-finding-page.grift.json` holds one `page`, two `panel` nodes of `coalfire_vdr`'s `coalfire_finding` type (`part` `breakdown`, header hidden, above `part` `walkthrough`), one `module` Search whose runner is `coalfire_vdr`'s `coalfire-finding`, a `USES_SEARCH` edge from each panel to it and a `USES_PANEL` edge from the page to each panel. The Search's `input_schema` names `finding_id`, `component_id`, `owner_id`, `container_id`, `configuration_id` (default: the playground's) and `fedramp_class` (default `c`), so the page forwards those query parameters to it.

| ACID | Title | Status | Description | Notes |
| --- | --- | :---: | --- | --- |
| req-rampart-20x-playground-page-coalfire-finding-1 | Page And Panels | Proposed | The bundle holds one page with slug `/playground/coalfire/finding` and `discoverable` false, whose layout names exactly two panels, `breakdown` above `walkthrough`, each mounted by one `USES_PANEL` edge. | |
| req-rampart-20x-playground-page-coalfire-finding-2 | One Search, Linked | Proposed | Both panels are linked by `USES_SEARCH` to the one Search, whose runner key is `tap_plugin.coalfire_vdr.searches.finding:coalfire-finding` and whose `input_schema` has the six inputs above. | |
| req-rampart-20x-playground-page-coalfire-finding-3 | Data Only | Proposed | The bundle holds no search of another kind, no text panel and no script. | The explanation is the plugin's. |
| req-rampart-20x-playground-page-coalfire-finding-4 | A Row Opens And Walks | Proposed | Against a booted demo stack, a row of the examples table opens the page, which returns 200 and shows the breakdown and the nine steps of that row. | Checked against a booted stack, not by the bundle tests. |
