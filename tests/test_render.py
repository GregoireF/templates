# SPDX-License-Identifier: Apache-2.0
"""Renders the template for every kind and stack, and checks the result against utils.

utils is found through UTILS_DIR (default: ../utils next to this repository). Its
overlay schema (packages/json/overlay.schema.json) checks every rendered overlay;
`cue vet` against #Overlay also runs when `cue` is on PATH, for the rules the JSON
Schema export loses.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path

import jsonschema
import pytest
import yaml
from copier import run_copy
from copier.errors import CopierError

ROOT = Path(__file__).resolve().parent.parent
UTILS = Path(os.environ.get("UTILS_DIR", ROOT.parent / "utils")).resolve()
CONFIG = yaml.safe_load((ROOT / "copier.yml").read_text(encoding="utf-8"))
KIND_STACKS: dict[str, list[str]] = CONFIG["kind_stacks"]["default"]


def overlay_schema() -> dict:
    return json.loads((UTILS / "packages/json/overlay.schema.json").read_text(encoding="utf-8"))


def kinds_cue() -> dict[str, list[str]]:
    """The stacks of each kind, read from utils' norms/kinds.cue."""
    text = (UTILS / "norms/kinds.cue").read_text(encoding="utf-8")
    body = text[text.index("kinds: {\n\tcli:") :]
    found = re.findall(r'^\t"?([a-z0-9-]+)"?: \{\n\t\tsummary:[^\n]*\n\t\tstacks:\s*\[([^\]]*)\]', body, re.M)
    return {kind: re.findall(r'"([^"]+)"', stacks) for kind, stacks in found}


@dataclass
class Rendered:
    returncode: int
    stderr: str


@pytest.fixture(scope="session")
def source(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """The template outside git: Copier then renders the files as they are, with no clone per test."""
    src = tmp_path_factory.mktemp("source")
    shutil.copy2(ROOT / "copier.yml", src / "copier.yml")
    shutil.copytree(ROOT / "template", src / "template")
    return src


def render(tmp_path: Path, source: Path, **answers: object) -> Rendered:
    data = {
        "name": "demo",
        "description": "Demo project that proves the template renders.",
        "stack": "go",
        "kind": "cli",
        "topics": ["demo"],
        "areas": ["docs"],
    } | answers
    try:
        run_copy(str(source), tmp_path / "out", data=data, defaults=True, unsafe=True, quiet=True)
    except (ValueError, CopierError) as error:
        return Rendered(1, str(error))
    return Rendered(0, "")


def overlay_json(out: Path) -> dict:
    text = (out / ".github/utils.cue").read_text(encoding="utf-8")
    return json.loads("\n".join(line for line in text.splitlines() if not line.startswith("//")))


def test_choices_match_utils() -> None:
    defs = overlay_schema()["$defs"]
    assert CONFIG["kind"]["choices"] == defs["Kind"]["enum"]
    assert CONFIG["distribution"]["choices"] == defs["Channel"]["enum"]
    assert set(CONFIG["stack"]["choices"]) == set(defs["Stack"]["enum"])
    assert KIND_STACKS == kinds_cue()


CASES = [(kind, stack) for kind, stacks in KIND_STACKS.items() for stack in stacks]


@pytest.mark.parametrize(("kind", "stack"), CASES, ids=[f"{k}-{s}" for k, s in CASES])
def test_every_kind_and_stack_renders(tmp_path: Path, source: Path, kind: str, stack: str) -> None:
    result = render(tmp_path, source, kind=kind, stack=stack)
    assert result.returncode == 0, result.stderr
    out = tmp_path / "out"
    jsonschema.validate(overlay_json(out), overlay_schema())
    for path in out.rglob("*"):
        if path.is_file() and path.suffix in {".md", ".toml", ".cue", ".yml"}:
            text = path.read_text(encoding="utf-8")
            name = path.relative_to(out)
            assert "{{" not in text and "{%" not in text, f"{name}: unrendered Jinja"
            assert text.endswith("\n") and not text.endswith("\n\n"), f"{name}: must end with one newline"
            assert "\n\n\n" not in text, f"{name}: two blank lines in a row"


@pytest.mark.parametrize(
    ("license", "texts"),
    [("Apache-2.0", ["Apache-2.0.txt"]), ("MIT", ["MIT.txt"]), ("MIT OR Apache-2.0", ["Apache-2.0.txt", "MIT.txt"])],
)
def test_license_texts(tmp_path: Path, source: Path, license: str, texts: list[str]) -> None:
    result = render(tmp_path, source, license=license)
    assert result.returncode == 0, result.stderr
    out = tmp_path / "out"
    assert sorted(p.name for p in (out / "LICENSES").iterdir()) == texts
    reuse = (out / "REUSE.toml").read_text(encoding="utf-8")
    assert f"SPDX-License-Identifier = '{license}'" in reuse


def test_full_cli(tmp_path: Path, source: Path) -> None:
    result = render(
        tmp_path,
        source,
        distribution=["homebrew", "scoop", "winget", "nix", "github-release"],
        pages=True,
        visibility="public",
        provenance=True,
    )
    assert result.returncode == 0, result.stderr
    out = tmp_path / "out"
    readme = (out / "README.md").read_text(encoding="utf-8")
    for needle in ["brew trust --formula gregoiref/tap/demo", "scoop install gregoiref/demo",
                   "winget install --id GregoireF.demo --exact", "gh attestation verify", "gh-badge-level2.svg"]:
        assert needle in readme
    overlay = overlay_json(out)["repository"]
    assert overlay["homepage"] == "https://gregoiref.github.io/demo/"
    assert overlay["features"]["pages"] is True


def test_slsa_badge_waits_for_provenance(tmp_path: Path, source: Path) -> None:
    result = render(tmp_path, source, distribution=["github-release"])
    assert result.returncode == 0, result.stderr
    assert "gh-badge-level2.svg" not in (tmp_path / "out" / "README.md").read_text(encoding="utf-8")


def test_private_repository_has_no_public_scanning(tmp_path: Path, source: Path) -> None:
    result = render(tmp_path, source, visibility="private")
    assert result.returncode == 0, result.stderr
    features = overlay_json(tmp_path / "out")["repository"]["features"]
    assert features["codeScanning"] is False
    assert features["scorecardPublish"] is False


@pytest.mark.parametrize(
    "answers",
    [
        {"kind": "action", "stack": "rust"},
        {"distribution": ["npm"]},
        {"distribution": ["homebrew"], "kind": "library"},
        {"name": "not a name"},
        {"description": "No final period"},
        {"topics": ["Not-Lowercase"]},
        {"homepage": "http://insecure.example"},
    ],
    ids=["rust-action", "npm-from-go", "tap-library", "bad-name", "no-period", "bad-topic", "http-homepage"],
)
def test_invalid_answers_are_refused(tmp_path: Path, source: Path, answers: dict) -> None:
    result = render(tmp_path, source, **answers)
    assert result.returncode != 0
    assert not (tmp_path / "out" / "README.md").exists()


@pytest.mark.skipif(shutil.which("cue") is None, reason="cue is not on PATH")
@pytest.mark.parametrize(("kind", "stack"), CASES[::4], ids=[f"{k}-{s}" for k, s in CASES[::4]])
def test_overlay_meets_cue_definition(tmp_path: Path, source: Path, kind: str, stack: str) -> None:
    assert render(tmp_path, source, kind=kind, stack=stack).returncode == 0
    vet = subprocess.run(
        ["cue", "vet", "-c", "-d", "#Overlay", "./norms", "json:", "-"],
        cwd=UTILS,
        input=json.dumps(overlay_json(tmp_path / "out")),
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )
    assert vet.returncode == 0, vet.stderr
