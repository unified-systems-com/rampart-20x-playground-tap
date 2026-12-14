# Rampart 20x Playground

> **Early-release software.** This is a working prototype. Pages change often, some are unfinished, and the specs are still moving. The vulnerabilities are real, the deployment is a mock-up. The code is published publicly to demonstrate capabilities in flight now and gather collaborators working on FedRAMP 20x vulnerability detection and response (VDR). If you're interested in participating please reach out to [george@criticalsec.com](mailto:george@criticalsec.com).

![The mock deployment as drawn from the graph: an AWS GovCloud account inside its authorization boundary, with the data flows, and cards for known-exploited vulnerabilities, embedded malicious code and coverage](docs/images/01-overview.png)

## Try it

There are three ways to run the playground. Pick one:

| | Option | Choose it to | You need | Start |
| --- | --- | --- | --- | --- |
| **1** | [**Visitor Codespace**](#1-visitor-codespace) | Look around in a browser | A GitHub account | [![Open the visitor Codespace](https://github.com/codespaces/badge.svg)](https://codespaces.new/unified-systems-com/rampart-20x-playground-tap) |
| **2** | [**Developer Codespace**](#2-developer-codespace) | Reach it over ssh, yourself or with an agent | A GitHub account and the [GitHub CLI](https://cli.github.com) | [![Open the developer Codespace](https://github.com/codespaces/badge.svg)](https://codespaces.new/unified-systems-com/rampart-20x-playground-tap?devcontainer_path=.devcontainer%2Fmaintainer%2Fdevcontainer.json) |
| **3** | [**Your own machine**](#3-your-own-machine) | Run it without GitHub | Docker or rootless Podman | [`deploy/compose.yml`](deploy/compose.yml) |

The two Codespace buttons look the same and open different things. The visitor Codespace has no ssh server, and a Codespace cannot be switched from one to the other after it is created.

### 1. Visitor Codespace

[![Open the visitor Codespace](https://github.com/codespaces/badge.svg)](https://codespaces.new/unified-systems-com/rampart-20x-playground-tap)

This opens your own private instance of the playground in a GitHub Codespace. What you see first is a code editor, not the playground. To get to the playground:

1. Wait for the editor to finish loading. It opens on a short page with these same steps. A new Codespace takes about eight minutes to start the site.
2. Open the editor's Ports panel and click the globe beside "Rampart 20x Playground". The site opens in a new tab; before it has started, that address shows an error, so wait a minute and reload. The terminal also prints "The 20x Playground is ready:" with the link.
3. Sign in with the GitHub account that opened the Codespace: choose "Get my code" and enter the code on GitHub. When GitHub says the device is connected, go back to the playground tab; it signs you in by itself. The playground pages are under `/playground`.

`gh codespace ssh` does not work here. For a shell, use the developer Codespace.

### 2. Developer Codespace

[![Open the developer Codespace](https://github.com/codespaces/badge.svg)](https://codespaces.new/unified-systems-com/rampart-20x-playground-tap?devcontainer_path=.devcontainer%2Fmaintainer%2Fdevcontainer.json)

This opens the same playground with a Debian dev box beside the app. The dev box has ssh, git, the GitHub CLI and Docker access to the running instance. The button selects the configuration named "Rampart 20x Playground - maintainer"; from GitHub's own menu it is Code, Codespaces, New with options.

The editor is not the playground here either. It opens on the same short page as the visitor Codespace, and its terminal prints "The 20x Playground is ready:" with the link. Open the site from the Ports panel and sign in as in option 1.

Connect your own shell or agent from your machine:

```
gh codespace ssh -c <name> -- bash -lc 'cd /workspace && git pull && docker ps'
```

Use `bash -lc` so the command gets the Codespace's GitHub credential for `git push` and `gh`. The repository is at `/workspace`; the app containers are `web` and `db`, reached with `docker exec`. `gh codespace list` shows the name.

### 3. Your own machine

You need Docker, or rootless Podman, on an amd64 or arm64 machine, and no checkout. Download [`deploy/compose.yml`](deploy/compose.yml) and run:

```
docker compose -f compose.yml up -d            # or: podman compose -f compose.yml up -d
docker compose -f compose.yml logs -f web      # wait for the admin enrolment link
```

The first start takes about two minutes once the images are downloaded. It prints one admin enrolment link; open it to register a passkey, then sign in at http://localhost:8000. The link is printed once and expires in an hour. `docker compose -f compose.yml down` stops it and keeps the data; add `-v` to delete it.

**Connect an AI agent over MCP.** The stack on your own machine serves TAP's read tools to an agent over the Model Context Protocol at `http://localhost:8000/api/mcp/`. It is on from the first start, and the agent signs in through TAP as you. MCP isn't supported in the Codespace yet; use the local compose stack. Register your client once; the command prints a client id:

```
docker compose -f compose.yml exec web /app/.venv/bin/python manage.py register_oauth_client \
  --name "Claude Code" \
  --redirect-uri http://localhost:8765/callback --redirect-uri http://127.0.0.1:8765/callback \
  --scope grid.read --scope grid.discover --scope grid.read_history --scope plugins.read --scope health.read
```

Then add the server to the client. For Claude Code:

```
claude mcp add --transport http --client-id <client id> --callback-port 8765 playground http://localhost:8000/api/mcp/
```

The client opens a browser to sign in with your passkey and asks you to approve what it may read. The tools only read. If you changed `PORT`, use it in the address; 8765 is the port the client listens on for the sign-in answer, and any free port works if you use the same one in both commands.

To learn more or to talk about applying this to your own VDR work, write to [george@criticalsec.com](mailto:george@criticalsec.com).

## What this is

FedRAMP 20x VDR requires a provider to evaluate every vulnerability on every asset: assign a Potential Agency Impact level (PAIN, N1 to N5) and meet the remediation time that level carries. FedRAMP publishes the levels and the timeframe matrix. It does not publish how to get from one vulnerability on one asset to a level.

This playground is an instance of [TAP, The Analogy Platform](https://github.com/unified-systems-com/tap) ([TAP in two pages](https://github.com/unified-systems-com/tap/blob/main/docs/doc-tap-intro.md)). TAP models the systems you are responsible for as a graph (nodes, edges, history and provenance) that people and AI agents query and extend. Here the graph holds a mock cloud deployment, its software, its vulnerabilities and findings, its teams, and the VDR answers computed from them. It demonstrates three things:

- **Evidence.** An evaluation records who decided, when, and the evidence behind it. Without evidence it stays at the worst case.
- **Coverage.** Progress is measured, not asserted: the share of inventory with a responsible team and with the right data classification, per category, recorded every hour.
- **Several VDR implementations on the same data.** Two run today: the method published by Matthew Venne of stackArmor, and Coalfire's. More can be added, and compared on the same findings.

Everything domain-specific in TAP is a plugin, so a method, a collector, a page or a report can be adapted by an AI agent working from the specs, or built as a new plugin.

## The pages

<table>
<tr>
<td align="center" valign="top"><a href="docs/images/01-overview.png"><img src="docs/images/thumbs/01-overview.png" width="260" alt="The Overview page"></a><br><sub><b>Overview</b><br>the mock deployment</sub></td>
<td align="center" valign="top"><a href="docs/images/02-vulnerabilities.png"><img src="docs/images/thumbs/02-vulnerabilities.png" width="260" alt="The Vulnerabilities page"></a><br><sub><b>Vulnerabilities</b><br>open and closed counts, CVSS and age</sub></td>
<td align="center" valign="top"><a href="docs/images/04-stackarmor.png"><img src="docs/images/thumbs/04-stackarmor.png" width="260" alt="The StackArmor page"></a><br><sub><b>StackArmor</b><br>PAIN distribution, every finding scored</sub></td>
</tr>
<tr>
<td align="center" valign="top"><a href="docs/images/05-finding-walkthrough.png"><img src="docs/images/thumbs/05-finding-walkthrough.png" width="260" alt="One finding walked through step by step"></a><br><sub><b>Finding walk-through</b><br>one vulnerability, twelve steps</sub></td>
<td align="center" valign="top"><a href="docs/images/06-reporting.png"><img src="docs/images/thumbs/06-reporting.png" width="260" alt="The status report"></a><br><sub><b>Reporting</b><br>agency part and internal part</sub></td>
<td align="center" valign="top"><a href="docs/images/07-coverage.png"><img src="docs/images/thumbs/07-coverage.png" width="260" alt="Responsibility coverage over time"></a><br><sub><b>Coverage</b><br>per category, hourly</sub></td>
</tr>
</table>

<sub>Click a thumbnail for the full-size screenshot.</sub>

| Page | Contents |
| --- | --- |
| **Overview** | The mock deployment (an AWS GovCloud account hosting the `git-serious` service, inside its authorization boundary) drawn from the graph, with cards for open known-exploited vulnerabilities, embedded-malicious-code findings and the two coverage figures. The red badge on a component is its count of open findings. |
| **Vulnerabilities** | Cards, charts and tables of every open vulnerability and affected component. A CVE page gives its score, exploitation signals, and the components and systems here that carry it. |
| **StackArmor** | The stackArmor method: the vulnerability's CVSS impact combined with what the asset requires for confidentiality, integrity and availability gives a PAIN level. Shows the formula, the whitepaper's five worked examples as data, every finding scored, and how many results rest on an assumption. |
| **Finding walk-through** | Opened from any row of the StackArmor findings table. One vulnerability on one component under one owner, in twelve steps from the finding to its deadline, with each value carried down and every assumed value marked. |
| **Reporting** | A print-ready status report in two parts, an agency part and an internal part below a cut line, with coverage figures, coverage trends and a countdown to 7 December 2026. |
| **Inventory, Data Classification, Teams** | The mock inventory in nine tables, the kinds of data it holds and which components carry each, and the teams that own things. The coverage charts are drawn here. |


## Where the data comes from

The deployment is a mock: accounts, resources, people and laptops are invented, and a keystone node in the graph says so. The vulnerabilities and findings are real, and static. They were generated from the CycloneDX SBOM, with vulnerability data, that TAP's own build produced for a published `tap-web` container image, and from a snapshot of the code-scanning and Dependabot alerts on TAP's repository. They are attached to components of the mock deployment so the methods have something to evaluate. Nothing is collected live from a real system.

## Run it from source

You need git, Docker (Docker Desktop, or Docker Engine with the Compose v2 plugin) and Python 3 on the host. The instance runs in containers; nothing is installed on the host.

```bash
mkdir -p ~/tap-sessions
git clone https://github.com/unified-systems-com/tap ~/tap-sessions/main
cd ~/tap-sessions/main
scripts/spawn-session.sh playground --from 'git+https://github.com/unified-systems-com/rampart-20x-playground-tap@v0.9.1#demo'
```

The script fetches this repository's demo record at the tagged release, checks it against its published digest, pulls the TAP images, installs the plugins the record pins from their public repositories, seeds the data and starts the hourly jobs. The first run takes several minutes. When it finishes it prints the URL and the sign-in details; the instance opens on `/playground`. The hourly jobs fetch the KSI catalogue and public vulnerability data, so the instance needs outbound network access. To remove it: `scripts/despawn-session.sh playground`.

TAP's own [README](https://github.com/unified-systems-com/tap#get-it-running) covers host prerequisites for Linux and what a session is.

## Under the hood

This repository is a data-only instance plugin, `rampart_20x_playground`. It ships no code: only seed data, pages and panel configuration for the plugins it composes.

| Plugin | Contribution |
| --- | --- |
| `aws_core`, `computing_core`, `git_core`, `github_core`, `identity_core` | Vocabulary for the deployment: cloud resources, programs and packages, repositories, people |
| `compliance_core` | Findings, vulnerabilities, coverage measures and the report panel |
| `fedramp_20x_vdr` | Each method's PAIN evaluations, the analysis records for reachability and likely exploitability, timeframes and deadlines |
| `stackarmor_vdr` | The stackArmor method and the finding walk-through |
| `fedramp_20x_ksi` | The Key Security Indicator catalogue (KSI pages are later work) |
| `vuln_mosaic` | Public vulnerability data: CVSS, KEV, EPSS |
| `mcp` | The MCP route at `/api/mcp/`, which carries TAP's read tools to an agent that signed in through TAP |

Pages are panels that read Searches, which are graph queries or small Python runners. Nothing the pages show is stored as a verdict: PAIN levels, clocks and coverage are computed from the graph when a page loads. Hourly jobs record coverage snapshots, refresh the KSI catalogue, refresh public vulnerability data, derive the VDR exposures, record their likely exploitability from KEV and EPSS, and evaluate them (StackArmor and Coalfire).

From v0.9.0 the playground runs on TAP 0.6.4 (`requires_tap = ">=0.6.4"`): every plugin its records install is at its 0.6.4 release, which reports runs through TAP's run report. `aws_core` and `github_core` made their collectors configurable at that release; the playground runs neither collector, needs no credential, and no longer seeds `aws_core`'s run configuration bundle. `vuln_mosaic` stopped seeding its refresh configuration and schedule, so the demo and codespace records declare the refresh configuration (`cvss_overwrite_sources: []`, fill-only, as before) and this plugin's `vuln_mosaic_schedule` bundle runs it hourly at minute 41. Boot it on a fresh volume: a grid that ran the older releases still holds their configurations.

From v0.9.1 the demo and codespace records fire VDR Exposures at boot and the StackArmor evaluations after it, so the evaluator has open exposures to evaluate on a fresh stack; this plugin's `vdr_exposures_schedule` (minute 50) and `stackarmor_eval_schedule` (minute 10) bundles run the two hourly. `fedramp_20x_ksi` moves to v0.5.5, whose KSI catalog collector follows FedRAMP's `force_by_class` release of the consolidated rules (v0.5.3 refused it as schema drift).

From the release that follows v0.9.7 there is no VDR MAX: `fedramp_20x_vdr` v0.6.0 removed that method, so its page, its hourly schedule and its boot step are gone here too. A method now writes a PAIN level only. Whether an exposure is internet-reachable or likely exploitable is an analysis record in `fedramp_20x_vdr`; its `kev_epss_exploitability` action writes the likely-exploitability record from KEV and EPSS, hourly at minute 0 under the one configuration the demo and codespace records declare (EPSS 0.20 when the exposure is reachable or not analyzed, 0.55 when it is not reachable; the values the StackArmor configuration carried before). A boot cannot run an action, so on a fresh stack likely exploitability reads as not analyzed, the worst case, until the top of the hour. The records install `fedramp_20x_vdr` v0.6.0, `stackarmor_vdr` v0.10.0 and `coalfire_vdr` v0.2.0. Boot it on a fresh volume: `fedramp_20x_vdr`'s migration refuses a grid that already holds evaluations.

From the fleet pass on TAP 0.7.1 (tap#1760) the playground required TAP 0.7.1, and from the `local` record it requires TAP 0.8.0 (`requires_tap = ">=0.8.0"`, tap#1903). Every plugin its records install is at its release on the 0.7.1 floor or later (`sigstore_core` v0.7.0, `github_core` v0.15.5, `fedramp_20x_ksi` v0.5.9, `vuln_mosaic` v0.11.1 and the rest). Each record declares its installation identity (tap#1759): the `ci` and `demo` records take the grid id and secret key from the environment, and the `codespace` record lets tap's initializer mint them into the installation volume. `vuln_mosaic` 0.11 keeps its stores in core's plugin data directory, so both compose files mount a plugin data volume.

The plan is `specs/spec-rampart_20x_playground-v0.md`; the other files in `specs/` cover individual pages.

## Credits

The StackArmor page implements the published method of Matthew Venne and stackArmor: [the whitepaper](https://stackarmor.github.io/rfc-fedramp-vdr/vdr-pain-cvss.pdf), [the site](https://stackarmor.github.io/rfc-fedramp-vdr/) and [the source](https://github.com/stackArmor/rfc-fedramp-vdr). Thank you to Matthew and stackArmor for publishing it in a form that could be tested against. The method is theirs; errors in this implementation are ours. Nothing here is affiliated with or endorsed by stackArmor or FedRAMP.

Developed with AI coding assistance (Claude Code) under the direction of the maintainer; each pull request records what was run and what was not.

## Licence

Apache-2.0, see `LICENSE`.

<details>
<summary>Developer notes: display data the Overview reads</summary>

- **`icon_angle`** (dimension of an application flow, degrees): the way the flow points. **0 = north / up, 90 = east, 180 = south, 270 = west**
  (default 90). The Overview turns only the flow's circle icon (the data marker) to it. Arrows always point from the session initiator (the flow's source) to the target (its destination): the arrowhead is on the destination end whatever the angle. Today: `source pull` 270,
  `code` 270, `administration` 0, `customer data` and `database` 90. It is a marked playground exception in `landing.js`
  (exception 38) that becomes a per-node `icon_angle` display hint in tap_viz.

</details>
