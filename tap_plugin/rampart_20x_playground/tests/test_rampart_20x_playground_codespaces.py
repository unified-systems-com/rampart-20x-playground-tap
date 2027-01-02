"""The Codespaces launch, read as files (`req-rampart-20x-playground-codespaces-*`).

These tests read JSON, TOML and text only. That a Codespace comes up is checked by running the compose file; see the spec's Known gaps."""

from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess  # nosec B404
import tomllib
from pathlib import Path

import pytest

PACKAGE_ROOT = Path(__file__).resolve().parents[1]
REPO = PACKAGE_ROOT.parents[1]
DEVCONTAINER = REPO / ".devcontainer"
RECORD = PACKAGE_ROOT / "boot" / "codespace.boot.json"


def _record() -> dict:
    return json.loads(RECORD.read_text(encoding="utf-8"))


def _demo() -> dict:
    return json.loads((PACKAGE_ROOT / "boot" / "demo.boot.json").read_text(encoding="utf-8"))


def _devcontainer() -> dict:
    return json.loads((DEVCONTAINER / "devcontainer.json").read_text(encoding="utf-8"))


def _compose() -> str:
    return (DEVCONTAINER / "docker-compose.yml").read_text(encoding="utf-8")


def _deploy() -> str:
    return (REPO / "deploy" / "compose.yml").read_text(encoding="utf-8")


def _images(compose: str) -> list[str]:
    return re.findall(r"^\s+image:\s*(\S+)", compose, flags=re.M)


VISITOR_IDENTITY = "sh /opt/playground/codespace-identity.sh /run/tap-codespace-identity.env"


@pytest.mark.spec("req-rampart-20x-playground-codespaces-1")
@pytest.mark.parametrize(("read", "product"), [(_compose, "rampart-20x-playground-web"), (_deploy, "rampart-20x-playground-web-local")], ids=["codespace", "deploy"])
def test_published_images_only(read, product: str) -> None:
    compose = read()
    images = _images(compose)
    # Immutable: a digest and nothing else (a tag is movable, and tag@digest does not parse in Codespaces).
    assert len(images) == 2, images
    assert re.fullmatch(r"ghcr\.io/unified-systems-com/tap-db@sha256:[0-9a-f]{64}", images[0]), images
    # Each file runs its own record's product image: the Codespace the `codespace` record's, the local stack the `local` one's.
    assert re.fullmatch(rf"ghcr\.io/unified-systems-com/{product}@sha256:[0-9a-f]{{64}}", images[1]), images
    assert not re.search(r"^\s+build:", compose, flags=re.M)
    assert not re.search(r"-\s*\.\.?/?:/app\b|:/app\s*$", compose, flags=re.M)  # no checkout mounted over /app
    # A product image refuses to start under a mount over the environment it ships.
    assert not re.search(r":/app/(\.venv|tap-product)\b", compose)


@pytest.mark.spec("req-rampart-20x-playground-codespaces-1")
def test_both_compose_files_pin_the_same_tap_db_and_their_own_product_image() -> None:
    (codespace_db, codespace_web), (deploy_db, deploy_web) = _images(_compose()), _images(_deploy())
    assert codespace_db == deploy_db
    # A product image carries one record and refuses to start against another, so the two differ (owner ruling Q510).
    assert codespace_web != deploy_web


@pytest.mark.spec("req-rampart-20x-playground-codespaces-2")
def test_the_record_ships_with_its_digest_and_is_baked_and_selected() -> None:
    manifest = tomllib.loads((PACKAGE_ROOT / "tap-plugin.toml").read_text(encoding="utf-8"))
    entry = next(r for r in manifest["boot"]["records"] if r["name"] == "codespace")
    digest = hashlib.sha256(json.dumps(_record(), sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()).hexdigest()
    assert entry["sha256"] == digest
    # The product image carries the record; a mount over it would run a record the image was not built for.
    publish = (REPO / ".github" / "workflows" / "publish-image.yml").read_text(encoding="utf-8")
    assert re.search(r"^\s+record: tap_plugin/rampart_20x_playground/boot/codespace\.boot\.json$", publish, flags=re.M)
    assert re.search(r"^\s+profile: codespace$", publish, flags=re.M)
    compose, deploy = _compose(), _deploy()
    assert "codespace.boot.json" not in compose and "codespace.boot.json" not in deploy
    assert re.search(r"TAP_CODESPACE_BOOT_PROFILE:\s*codespace\b", compose) and re.search(r"TAP_BOOT_PROFILE:\s*codespace\b", compose)
    # The local stack runs the `local` record's image, which refuses any other profile.
    assert re.search(r"TAP_BOOT_PROFILE:\s*local\b", deploy) and "TAP_BOOT_PROFILE: codespace" not in deploy


@pytest.mark.spec("req-rampart-20x-playground-codespaces-3")
def test_deploy_profile_with_owner_only_device_flow() -> None:
    record = _record()
    assert record["profile_kind"] == "deploy"
    (provider,) = record["auth"]["providers"]
    assert provider["device_flow"] is True and provider["owner_only"] is True and provider["client_id"]
    assert "client_secret" not in json.dumps(provider)
    assert record["auth"]["local_password_enabled"] is False


def _without_wait(steps: list[dict]) -> list[dict]:
    """Steps with the fields that only say how long a fire-collector step waits removed."""
    return [{k: v for k, v in s.items() if not (s["type"] == "fire-collector" and k in ("timeout_seconds", "note"))} for s in steps]


# (codespace self rev, demo self rev) while a release waits for its codespace follow-up; empty otherwise.
RELEASE_WINDOW: set[tuple[str, str]] = set()


@pytest.mark.spec("req-rampart-20x-playground-codespaces-4")
def test_the_same_plugins_as_the_demo_and_no_credential() -> None:
    mine, demo = _record(), _demo()
    # The self entry is the one place the records differ: the demo record ships inside the release it
    # installs, so it cannot carry that release's commit; this record is baked into the product image from
    # this repository and does carry it (the Codespaces review, High: no mutable tag). Same repo and tag, plus the
    # commit, with one named exception: between a release and the follow-up that pins it by commit (#158, #165)
    # the codespace entry carries the release before, because a tag's commit cannot exist in the tree it is cut
    # from. RELEASE_WINDOW names that pair; the release-prep PR adds it and the follow-up empties it.
    me = "rampart_20x_playground"
    mine_self = next(p for p in mine["install"]["plugins"] if p["slug"] == me)
    demo_self = next(p for p in demo["install"]["plugins"] if p["slug"] == me)
    assert mine_self["source"]["url"] == demo_self["source"]["url"]
    pair = (mine_self["source"]["rev"], demo_self["source"]["rev"])
    assert pair[0] == pair[1] or pair in RELEASE_WINDOW, pair
    assert re.fullmatch(r"[0-9a-f]{40}", mine_self["source"]["commit"])
    assert [p for p in mine["install"]["plugins"] if p["slug"] != me] == [p for p in demo["install"]["plugins"] if p["slug"] != me]
    # The population is the demo's except for how the one fire-collector step waits (see the next test).
    assert _without_wait(mine["population"]["steps"]) == _without_wait(demo["population"]["steps"])
    assert not any("credential" in p["source"] for p in mine["install"]["plugins"])
    assert mine["web"] == demo["web"]


@pytest.mark.spec("req-rampart-20x-playground-codespaces-4")
def test_the_instance_is_named_in_the_record_not_in_the_environment() -> None:
    """The header and page title carry the record's branding name; the compose file no longer sets TAP_PRODUCT_NAME."""
    assert _record()["web"]["branding"] == {"name": "20x Playground"}
    assert _demo()["web"]["branding"] == _record()["web"]["branding"]
    assert "TAP_PRODUCT_NAME" not in _compose()


@pytest.mark.spec("req-rampart-20x-playground-codespaces-5")
def test_no_secret_ships_or_is_made_before_the_codespace_starts() -> None:
    """A prebuild runs initializeCommand, so anything it generated would be shared by every Codespace made from it."""
    compose = _compose()
    assert not re.search(r"PASSWORD:\s*[\"']?(tap|password|changeme|dev)[\"']?\s*$", compose, flags=re.M | re.I)
    # Only the bootstrap password, which tap's initializer re-keys at the Codespace's first start.
    passwords = set(re.findall(r"(?:PASSWORD: |tap:)([^@\s]+)", compose))
    assert passwords == {"bootstrap-replaced-at-first-start"}, passwords
    assert "SECRET_KEY" not in compose and "TAP_GRID_ID" not in compose and "SEARCH_READONLY" not in compose
    maintainer = json.loads((DEVCONTAINER / "maintainer" / "devcontainer.json").read_text(encoding="utf-8"))
    for init in (_devcontainer()["initializeCommand"], maintainer["initializeCommand"]):
        assert "openssl" not in init and "secret" not in init and not re.search(r"(^|[\s/>])\.env\b", init)
    ignore = (REPO / ".gitignore").read_text(encoding="utf-8")
    for name in ("tap-codespace.env", "codespace-identity.env"):
        assert f"/.devcontainer/{name}" in ignore


@pytest.mark.spec("req-rampart-20x-playground-codespaces-6")
def test_the_writable_paths_the_entrypoint_needs_are_provided() -> None:
    compose, init = _compose(), _devcontainer()["initializeCommand"]
    assert "./tap-codespace.env:/run/tap-codespace.env" in compose and "tap-codespace.env" in init
    # The installation's identity lives in a named volume the initializer owns, not in the workspace.
    assert re.search(r"^\s+- installation:/var/lib/tap/installation$", compose, flags=re.M)
    assert re.search(r"^\s+TAP_INSTALLATION_DIR: /var/lib/tap/installation$", compose, flags=re.M)
    assert re.search(r"^  installation:$", compose, flags=re.M)
    # The record mints its identity (tap#1731): the initializer runs, and nothing in the environment names the key or grid.
    identity = _record()["identity"]
    assert (identity["grid_id"], identity["secret_key"]) == ("mint", "mint")
    # vuln_mosaic keeps "state" in core's plugin data root, so the volume and the setting come together.
    for text in (compose, _deploy()):
        assert re.search(r"^\s+- plugin_data:/var/lib/tap/plugin-data$", text, flags=re.M)
        assert re.search(r"^\s+TAP_PLUGIN_DATA_ROOT: /var/lib/tap/plugin-data$", text, flags=re.M)
    assert re.search(r"^  plugin_data:$", compose, flags=re.M) and re.search(r"^  plugin_data: \{\}$", _deploy(), flags=re.M)
    assert ".codespace-secret-key" not in compose
    # World-writable, not owned by uid: rootless Podman refuses a tmpfs `uid=`.
    assert re.search(r"/app/logs:[^\n]*mode=1777", compose) and not re.search(r"/app/logs:[^\n]*uid=", compose)
    assert re.search(r"TAP_BOOT_INSTALL__SNAPSHOT_BEFORE_MIGRATE:\s*\"false\"", compose)
    # A new Codespace builds its empty database from the models instead of replaying every migration.
    assert re.search(r"TAP_BOOT_INSTALL__SCHEMA_FROM_MODELS:\s*\"true\"", compose)
    for var in ("CODESPACES", "CODESPACE_NAME", "GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN", "GITHUB_USER", "GITHUB_API_URL"):
        assert f"{var}:" in compose


#: The keys `web` may take from the environment compose was run in. In a prebuilt Codespace that is the prebuild's
#: environment, so each must be one the start corrects: the three the identity file replaces, and CODESPACES, which
#: Codespaces sets itself.
CORRECTED_AT_START = {"CODESPACES", "CODESPACE_NAME", "GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN", "GITHUB_USER"}


@pytest.mark.spec("req-rampart-20x-playground-codespaces-18")
def test_nothing_web_reads_at_start_is_left_at_the_prebuilds_value() -> None:
    """Seen 2026-12-13: `web` kept the prebuild's internal GITHUB_API_URL, the owner never resolved and the start stopped."""
    compose = _compose()
    assert re.search(r"^\s+GITHUB_API_URL: https://api\.github\.com$", compose, flags=re.M)
    lines = [line for line in compose.splitlines() if not line.lstrip().startswith("#")]
    taken = {name for line in lines for name in re.findall(r"\$\{([A-Z0-9_]+)", line)}
    assert taken == CORRECTED_AT_START
    # The identity file carries exactly the three, so a fourth key taken from the environment would stay stale.
    script = (DEVCONTAINER / "codespace-identity.sh").read_text(encoding="utf-8")
    assert set(re.findall(r"_key ([A-Z_]+)", script)) == CORRECTED_AT_START - {"CODESPACES"}


@pytest.mark.spec("req-rampart-20x-playground-codespaces-7")
def test_the_collector_runs_when_the_workers_start_and_nothing_boots_twice() -> None:
    assert _record()["population"]["on_failure"] == "continue"
    # The first boot queues the job; the workers claim it once they start. No second `manage.py boot`: the one
    # postStartCommand writes the identity file and nothing else (req-rampart-20x-playground-codespaces-15).
    assert _devcontainer()["postStartCommand"] == VISITOR_IDENTITY
    assert "manage.py" not in (DEVCONTAINER / "codespace-identity.sh").read_text(encoding="utf-8")


@pytest.mark.spec("req-rampart-20x-playground-codespaces-8")
def test_the_port_is_forwarded_and_stays_private() -> None:
    dev = _devcontainer()
    assert dev["service"] == "web" and dev["overrideCommand"] is False and dev["forwardPorts"] == [8000]
    assert dev["portsAttributes"]["8000"]["onAutoForward"] == "openBrowser"
    assert "visibility" not in json.dumps(dev).lower() and "public" not in json.dumps(dev["portsAttributes"]).lower()


@pytest.mark.spec("req-rampart-20x-playground-codespaces-7")
def test_the_collector_step_is_the_demo_records_and_runs_in_the_first_boot() -> None:
    """tap starts the job workers before the Codespace boot, so the step needs no shortened wait and the preflight stays on."""
    pop = _record()["population"]
    assert "collector_preflight" not in pop and "collector_preflight" not in _demo()["population"]
    step = next(s for s in pop["steps"] if s["type"] == "fire-collector")
    assert "timeout_seconds" not in step
    assert pop["on_failure"] == "continue"


@pytest.mark.spec("req-rampart-20x-playground-codespaces-3")
def test_the_login_uses_the_playgrounds_own_oauth_app_not_the_git_serious_demos() -> None:
    """GitHub names the app on the consent screen and the device page, so the playground must not borrow git-serious-demo's."""
    provider = _record()["auth"]["providers"][0]
    assert provider["client_id"] == "Ov23ctxWGaTmdJUM6ItQ"
    assert provider["client_id"] != "Ov23li7DZ17aqmEpyHSL"  # tap's own git-serious Codespace demo app


@pytest.mark.spec("req-rampart-20x-playground-codespaces-14")
def test_the_visitor_is_told_where_the_site_is() -> None:
    """The editor opens first and is not the playground, so it opens on a page that says so and its terminal prints the address."""
    dev, compose = _devcontainer(), _compose()
    # The editor opens on a folder holding one page, not on /app (tap's own code and README in the image).
    assert dev["workspaceFolder"] == "/welcome" and "./welcome:/welcome:ro" in compose
    assert dev["customizations"]["vscode"]["settings"]["workbench.startupEditor"] == "readme"
    assert [p.name for p in (DEVCONTAINER / "welcome").iterdir()] == ["README.md"]
    welcome = (DEVCONTAINER / "welcome" / "README.md").read_text(encoding="utf-8")
    assert "not the playground" in welcome and "The 20x Playground is ready:" in welcome
    # The Ports panel comes first: it needs nothing printed, and it is what worked on 2026-12-13 (Issue# 197).
    assert welcome.index("**Ports** panel") < welcome.index("**Terminal** panel")
    assert "go back to the playground tab" in welcome
    # The terminal runs a mounted script (a short command line, since the terminal echoes it) that waits and prints the link.
    assert dev["postAttachCommand"] == "sh /opt/playground/site-ready.sh"
    assert "./site-ready.sh:/opt/playground/site-ready.sh:ro" in compose
    script = (DEVCONTAINER / "site-ready.sh").read_text(encoding="utf-8")
    assert "http://127.0.0.1:8000/" in script  # waits for the site itself, inside the container
    assert "The 20x Playground is ready: https://$name-8000.$domain" in script
    assert "manage.py" not in script  # a message, not a second boot (req-rampart-20x-playground-codespaces-7)
    maintainer = json.loads((DEVCONTAINER / "maintainer" / "devcontainer.json").read_text(encoding="utf-8"))
    # The maintainer's editor attaches to `devbox` at the checkout, so it is told the same two ways: the same page,
    # opened by path, and the same script, pointed at `web` (the site is not local to `devbox`).
    assert maintainer["workspaceFolder"] == "/workspace"
    assert maintainer["postAttachCommand"] == "sh /workspace/.devcontainer/site-ready.sh"
    assert maintainer["customizations"]["codespaces"]["openFiles"] == [".devcontainer/welcome/README.md"]
    overlay = (DEVCONTAINER / "maintainer" / "docker-compose.yml").read_text(encoding="utf-8")
    assert 'TAP_SITE_PROBE_URL: "http://web:8000/"' in overlay
    assert "TAP_CODESPACE_IDENTITY: /workspace/.devcontainer/codespace-identity.env" in overlay
    assert maintainer["postStartCommand"].endswith(" /workspace/.devcontainer/codespace-identity.env")


def _site_ready(tmp_path: Path, identity: str, env: dict[str, str]) -> str:
    """Run site-ready.sh with a `curl` that answers at once, and return what it prints."""
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    (bin_dir / "curl").write_text(f'#!/bin/sh\necho "$@" >> "{tmp_path}/curl.args"\nexit 0\n', encoding="utf-8")
    (bin_dir / "curl").chmod(0o755)
    identity_file = tmp_path / "identity.env"
    identity_file.write_text(identity, encoding="utf-8")
    run_env = {"PATH": f"{bin_dir}:{os.environ['PATH']}", "TAP_CODESPACE_IDENTITY": str(identity_file), **env}
    done = subprocess.run(  # nosec B603
        ["/bin/sh", str(DEVCONTAINER / "site-ready.sh")], env=run_env, capture_output=True, text=True, timeout=30, check=True
    )
    return done.stdout


@pytest.mark.spec("req-rampart-20x-playground-codespaces-14")
def test_the_printed_address_is_the_identity_files_not_the_prebuilds(tmp_path: Path) -> None:
    """A prebuilt Codespace's container has an empty CODESPACE_NAME in its environment; the identity file has the name."""
    identity = "CODESPACE_NAME=quiet-fig-abc123\nGITHUB_CODESPACES_PORT_FORWARDING_DOMAIN=app.github.dev\nGITHUB_USER=someone\n"
    out = _site_ready(tmp_path, identity, {"CODESPACE_NAME": "", "GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN": "stale.example"})
    assert "The 20x Playground is ready: https://quiet-fig-abc123-8000.app.github.dev\n" in out
    assert "Ports panel" in out and "come back to the playground tab" in out


@pytest.mark.spec("req-rampart-20x-playground-codespaces-14")
def test_with_no_name_anywhere_the_terminal_points_at_the_ports_panel(tmp_path: Path) -> None:
    out = _site_ready(tmp_path, "", {})
    assert "https://-8000." not in out
    assert 'The 20x Playground is ready: open the Ports panel and choose the globe icon beside "Rampart 20x Playground".' in out
    readme = (REPO / "README.md").read_text(encoding="utf-8")
    try_it = readme.split("## Try it", 1)[1].split("\n## ", 1)[0]
    assert "not the playground" in try_it and "The 20x Playground is ready:" in try_it and "Ports panel" in try_it


@pytest.mark.spec("req-rampart-20x-playground-codespaces-14")
def test_from_the_dev_box_the_probe_goes_to_web_under_the_forwarded_host(tmp_path: Path) -> None:
    """`web` answers a Host it does not know with 400, so the dev box's probe names the forwarded address as its Host."""
    identity = "CODESPACE_NAME=quiet-fig-abc123\nGITHUB_CODESPACES_PORT_FORWARDING_DOMAIN=app.github.dev\n"
    out = _site_ready(tmp_path, identity, {"TAP_SITE_PROBE_URL": "http://web:8000/"})
    args = (tmp_path / "curl.args").read_text(encoding="utf-8")
    assert "-H Host: quiet-fig-abc123-8000.app.github.dev http://web:8000/" in args and "127.0.0.1" not in args
    assert "The 20x Playground is ready: https://quiet-fig-abc123-8000.app.github.dev\n" in out


@pytest.mark.spec("req-rampart-20x-playground-codespaces-14")
def test_in_the_visitor_container_the_probe_is_local_and_names_no_host(tmp_path: Path) -> None:
    _site_ready(tmp_path, "CODESPACE_NAME=quiet-fig-abc123\n", {})
    assert (tmp_path / "curl.args").read_text(encoding="utf-8").strip() == "-s -f -o /dev/null --max-time 3 http://127.0.0.1:8000/"


def _write_identity(tmp_path: Path, shared: str) -> tuple[subprocess.CompletedProcess[str], Path]:
    """Run codespace-identity.sh against a stand-in for Codespaces' shared env file."""
    src = tmp_path / "shared.env"
    src.write_text(shared, encoding="utf-8")
    script = tmp_path / "codespace-identity.sh"
    body = (DEVCONTAINER / "codespace-identity.sh").read_text(encoding="utf-8")
    assert body.count("/workspaces/.codespaces/shared/.env") == 1
    script.write_text(body.replace("/workspaces/.codespaces/shared/.env", str(src)), encoding="utf-8")
    dst = tmp_path / "identity.env"
    dst.write_text("", encoding="utf-8")
    run = subprocess.run(["sh", str(script), str(dst)], capture_output=True, text=True, timeout=30, check=False)  # noqa: S603, S607
    return run, dst


@pytest.mark.spec("req-rampart-20x-playground-codespaces-15")
def test_a_prebuilt_codespace_is_named_at_start(tmp_path: Path) -> None:
    compose, dev = _compose(), _devcontainer()
    assert "./codespace-identity.env:/run/tap-codespace-identity.env" in compose
    assert "TAP_CODESPACE_IDENTITY: /run/tap-codespace-identity.env" in compose
    assert "./codespace-identity.sh:/opt/playground/codespace-identity.sh:ro" in compose
    assert dev["postStartCommand"] == VISITOR_IDENTITY and "codespace-identity.env" in dev["initializeCommand"]
    # The shared file is never mounted: it carries the Codespace's tokens.
    assert ".codespaces" not in compose
    run, dst = _write_identity(
        tmp_path,
        'GITHUB_TOKEN=ghu_secret\nCODESPACE_NAME="cs-abc"\nGITHUB_CODESPACES_PORT_FORWARDING_DOMAIN=app.github.dev\n'
        "GITHUB_USER=octocat\nGITHUB_CODESPACE_TOKEN=cs_secret\n",
    )
    assert run.returncode == 0, run.stderr
    assert dst.read_text(encoding="utf-8") == (
        "CODESPACE_NAME=cs-abc\nGITHUB_CODESPACES_PORT_FORWARDING_DOMAIN=app.github.dev\nGITHUB_USER=octocat\n"
    )


@pytest.mark.spec("req-rampart-20x-playground-codespaces-17")
def test_the_playground_runs_locally_from_one_file() -> None:
    deploy = _deploy()
    # The initializer mints this installation's identity into a named volume; the file carries only a bootstrap password.
    assert re.search(r"^\s+TAP_INSTALLATION_DIR: /var/lib/tap/installation$", deploy, flags=re.M)
    assert re.search(r"^\s+- installation:/var/lib/tap/installation$", deploy, flags=re.M)
    assert re.search(r"^  installation: \{\}$", deploy, flags=re.M)
    passwords = set(re.findall(r"(?:PASSWORD: |tap:)([^@\s]+)", deploy))
    assert passwords == {"bootstrap-replaced-at-first-start"}, passwords
    assert "SECRET_KEY" not in deploy and "TAP_GRID_ID" not in deploy
    # Loopback only (rootless Podman publishes on every interface otherwise), and the origin is that address.
    (port,) = re.findall(r"^\s+- \"(.+:8000)\"$", deploy, flags=re.M)
    assert port == "127.0.0.1:${PORT:-8000}:8000"
    assert re.search(r"^\s+TAP_BASE_URL: http://localhost:\$\{PORT:-8000\}$", deploy, flags=re.M)
    assert re.search(r"/app/logs:[^\n]*mode=1777", deploy) and "uid=" not in deploy
    assert "CODESPACE" not in deploy  # not a Codespace: the initializer's road, not the derivation
    # Nothing to set (owner ruling Q510): the only value read from the environment is the optional port, the first
    # admin comes from the printed link, and no owner is named because the `local` record has no provider to need one.
    assert set(re.findall(r"\$\{([A-Z_]+)", deploy)) == {"PORT"}
    assert re.search(r"^\s+TAP_FIRST_ADMIN_LINK: print$", deploy, flags=re.MULTILINE) and "TAP_AUTH_INSTANCE_OWNER" not in deploy
    # Nothing is in front of the stack, and tap has no default for the count (tap req-tap-serving-proxy-6).
    assert re.search(r'^\s+TAP_TRUSTED_PROXY_COUNT: "0"$', deploy, flags=re.MULTILINE)


LOCAL_RECORD = PACKAGE_ROOT / "boot" / "local.boot.json"
# What the local record adds to the codespace record. It also carries no sign-in provider (owner ruling Q510);
# everything else in the two is the same.
MCP_SECTIONS = ("ai", "api", "secrets")


def _local() -> dict:
    return json.loads(LOCAL_RECORD.read_text(encoding="utf-8"))


@pytest.mark.spec("req-rampart-20x-playground-codespaces-19")
def test_the_local_record_switches_mcp_on_with_nothing_placed_by_hand() -> None:
    from ._pins import assert_pinned

    record = _local()
    assert_pinned(record, "mcp")
    slugs = [p["slug"] for p in record["install"]["plugins"]]
    assert slugs.index("mcp") < slugs.index("rampart_20x_playground")
    assert set(record["ai"]["bounds"]) == {
        "requests_per_window", "window_seconds", "concurrent_calls", "statement_timeout_ms",
    }
    server = record["auth"]["agent_oauth"]
    assert server["enabled"] is True
    assert server["access_token_lifetime_seconds"] > 0 and server["refresh_token_lifetime_seconds"] > 0
    # The key is the installation's own: minted, so no record, image or person holds it.
    (key,) = [s for s in record["secrets"] if s["kind"] == "oidc_signing_key"]
    assert (key["scope"], key["key"], key["source"]) == ("auth", server["signing_key_ref"], "mint")
    assert record["identity"] == {**record["identity"], "grid_id": "mint", "secret_key": "mint"}
    (route,) = [c for c in record["configurations"] if c.get("receiver") == "mcp"]
    assert route["enabled"] is True and route["settings"]["allowed_origins"] == []
    # The exact list: a tool added to the record, a write tool above all, fails here until it is added on purpose.
    assert route["settings"]["tools"] == [
        "grid.schema.describe",
        "grid.query.help",
        "grid.query",
        "grid.search.list",
        "grid.search.describe",
        "grid.search.run",
        "grid.history.timeline",
        "cares.run.inspect",
        "plugins.list",
        "health.report",
    ]
    assert record["api"] == {"routes": ["mcp"]}


@pytest.mark.spec("req-rampart-20x-playground-codespaces-19")
def test_the_local_record_signs_in_by_passkey_link_only() -> None:
    """No provider, no password and no owner to supply: the first admin enrols through the printed one-time link."""
    auth = _local()["auth"]
    assert auth["providers"] == [] and auth["local_password_enabled"] is False
    assert auth.get("passkeys_enabled", True) is True and "only_provider" not in auth
    # No admin exists until the link is used, so the last-admin invariant must not stop the first boot.
    assert auth["allow_admin_lockout"] is True and "initial_admins" not in auth
    assert "owner_only" not in json.dumps(auth["providers"]) and "signing_key_secret" not in json.dumps(auth)


@pytest.mark.spec("req-rampart-20x-playground-codespaces-19")
def test_the_codespace_and_demo_records_ship_no_mcp() -> None:
    for record in (_record(), _demo()):
        assert "mcp" not in [p["slug"] for p in record["install"]["plugins"]]
        assert not set(MCP_SECTIONS) & set(record)
        assert "agent_oauth" not in record.get("auth", {})
        assert not [c for c in record.get("configurations", []) if c.get("receiver") == "mcp"]


@pytest.mark.spec("req-rampart-20x-playground-codespaces-19")
def test_the_local_record_is_the_codespace_record_plus_mcp_and_minus_the_github_provider() -> None:
    local, codespace = _local(), _record()
    for section in MCP_SECTIONS:
        del local[section]
    del local["auth"]["agent_oauth"]
    # Sign-in is the one other difference: the codespace record admits the Codespace's owner through GitHub, and
    # the local record declares no provider, because nothing on someone's own machine supplies an owner.
    assert local["auth"].pop("providers") == [] and len(codespace["auth"].pop("providers")) == 1
    assert local["auth"].pop("description") != codespace["auth"].pop("description")
    local["install"]["plugins"] = [p for p in local["install"]["plugins"] if p["slug"] != "mcp"]
    local["configurations"] = [c for c in local["configurations"] if c.get("receiver") != "mcp"]
    assert local.pop("description") != codespace.pop("description")
    assert local == codespace


@pytest.mark.spec("req-rampart-20x-playground-codespaces-19")
def test_the_local_record_ships_with_its_digest_and_is_baked_to_its_own_image() -> None:
    manifest = tomllib.loads((PACKAGE_ROOT / "tap-plugin.toml").read_text(encoding="utf-8"))
    entry = next(r for r in manifest["boot"]["records"] if r["name"] == "local")
    digest = hashlib.sha256(json.dumps(_local(), sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()).hexdigest()
    assert entry["sha256"] == digest
    workflows = REPO / ".github" / "workflows"
    publish, publish_local = ((workflows / name).read_text(encoding="utf-8") for name in ("publish-image.yml", "publish-image-local.yml"))
    split = lambda text: (text[: text.index("\njobs:\n")], text[text.index("\njobs:\n"):])
    (codespace_on, codespace_job), (local_on, local_job) = split(publish), split(publish_local)
    # One bake call per workflow: two calls in one run share core's digest artifact names (tap#2050).
    assert codespace_job.count("bake-product-image.yml@") == 1 and local_job.count("bake-product-image.yml@") == 1
    assert "WORKAROUND(unified-systems-com/tap#2050)" in local_on
    # The same triggers and guards: the default branch only, on a push or by hand, never a pull request.
    for on in (codespace_on, local_on):
        assert re.search(r"^  push:\n    branches: \[main\]$", on, flags=re.MULTILINE) and "  workflow_dispatch:" in on
        assert "pull_request" not in on.split("\nname: ")[1]
    guard = "if: github.ref == format('refs/heads/{0}', github.event.repository.default_branch)"
    assert guard in codespace_job and guard in local_job
    assert re.search(r"^\s+record: tap_plugin/rampart_20x_playground/boot/local\.boot\.json$", local_job, flags=re.MULTILINE)
    assert re.search(r"^\s+profile: local$", local_job, flags=re.MULTILINE)
    assert re.search(r"^\s+image: ghcr\.io/unified-systems-com/rampart-20x-playground-web-local$", local_job, flags=re.MULTILINE)
    assert re.search(r"^\s+image: ghcr\.io/unified-systems-com/rampart-20x-playground-web$", codespace_job, flags=re.MULTILINE)
    # Both images are built on one tap release: the same workflow commit and the same base digest.
    pins = lambda job: (re.findall(r"bake-product-image\.yml@([0-9a-f]{40})", job), re.findall(r"tap-web@sha256:([0-9a-f]{64})", job))
    assert pins(local_job) == pins(codespace_job) and all(len(found) == 1 for found in pins(local_job))
    # A change to a record publishes that record's image and not the other's.
    assert "boot/local.boot.json" in local_on and "publish-image-local.yml" in local_on and "boot/local.boot.json" not in codespace_on
    assert "boot/codespace.boot.json" in codespace_on and "boot/codespace.boot.json" not in local_on
