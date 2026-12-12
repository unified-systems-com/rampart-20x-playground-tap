"""What a boot record's pin of another plugin must look like, without naming a version.

A routine pin bump changes the tag and the commit and nothing else, so the tests assert the shape of a pin and what
the records must agree on, never a literal version (the pin bump of 2026-12-12 broke five tests that did). That a
tag still names its commit is checked where it can be, at install: core's pre-boot refuses a pin whose tag has moved.
"""

from __future__ import annotations

import re
from typing import Any

#: Every plugin the playground installs comes from the organisation's own repositories.
ORIGIN = "https://github.com/unified-systems-com/"
TAG = re.compile(r"v\d+\.\d+\.\d+")
COMMIT = re.compile(r"[0-9a-f]{40}")


def entry_of(record: dict[str, Any], slug: str) -> dict[str, Any]:
    """The one install entry of ``slug`` in a boot record."""
    (entry,) = [p for p in record["install"]["plugins"] if p["slug"] == slug]
    return entry


def assert_pinned(record: dict[str, Any], slug: str) -> dict[str, Any]:
    """``slug`` is installed from git at a released tag and that tag's commit, with no install credential."""
    source = entry_of(record, slug)["source"]
    assert source["type"] == "git", source
    assert source["url"].startswith(ORIGIN) and source["url"].removeprefix(ORIGIN).endswith("-tap"), source
    assert TAG.fullmatch(source["rev"]), source
    assert COMMIT.fullmatch(source["commit"]), source
    assert "credential" not in source
    return source
