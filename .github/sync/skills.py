#!/usr/bin/env python3
"""Takes the skills app.proxiima.ai serves into this plugin's `skills/`.

A Proxiima home serves its own plugin bundle beside its MCP address, `/plugin.tar.gz` beside
`/mcp`, rendered from the release the home runs: the skills of the Proxiima engine that release
pins, and the home's own. This plugin's `skills/` is that bundle's skills, so it says what the
server `.mcp.json` names does.

A skill comes over when its folder holds `SKILL.md` alone. One that carries anything else, such
as a script, stays in the home's own bundle: this plugin runs nothing on the user's machine.

    skills.py write   make `skills/` the served skills; when that changes them, raise the patch
                      version of every `.*-plugin/plugin.json` and of `server.json`
    skills.py check   exit 1 when `skills/` is not the served skills

Both print what changes. A bundle this plugin does not take, or none served, exits 2 and says why.
"""

from __future__ import annotations

import argparse
import http.client
import io
import json
import re
import shutil
import sys
import tarfile
import urllib.request
import zlib
from dataclasses import dataclass
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[2]
SKILL = "SKILL.md"
MCP_PATH = "/mcp"
ARCHIVE_PATH = "/plugin.tar.gz"
# The served bundle packs to about 33 kB.
MAX_PACKED = 4 * 1024 * 1024
MAX_UNPACKED = 32 * 1024 * 1024
# A skill name as Claude Code takes it: at most 64 lowercase letters, digits and hyphens.
SKILL_NAME = re.compile(r"[a-z0-9][a-z0-9-]{0,63}")
# Folder names Windows reserves, where a plugin with such a skill would not install.
WINDOWS_RESERVED = re.compile(r"(con|prn|aux|nul|com[1-9]|lpt[1-9])")
VERSION = re.compile(r"(\d+)\.(\d+)\.(\d+)")


class Refused(Exception):
    """What was served is not a bundle this plugin takes; the message says why."""


@dataclass(frozen=True)
class Served:
    """The skills of a bundle that this plugin takes, and the ones it leaves out."""

    skills: dict[str, bytes]
    """Each skill's `SKILL.md`, by the skill's name."""
    left_out: dict[str, list[str]]
    """Each skill left in the home's bundle, with the files beside its `SKILL.md`."""


def mcp_url(root: Path) -> str:
    """The MCP address the plugin's `.mcp.json` names."""
    (server,) = json.loads((root / ".mcp.json").read_text())["mcpServers"].values()
    return server["url"]


def archive_url(mcp: str) -> str:
    """Where the home whose MCP address is `mcp` serves its bundle."""
    if not mcp.endswith(MCP_PATH):
        raise SystemExit(f"{mcp} does not end in {MCP_PATH}, so no home serves a bundle beside it")
    return mcp[: -len(MCP_PATH)] + ARCHIVE_PATH


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        del req, fp, msg, headers
        raise Refused(f"answered {code} towards {newurl}; the bundle is taken only from the address itself")


def fetch(url: str) -> bytes:
    """The bytes `url` serves, without following a redirect."""
    chunks, size = [], 0
    with urllib.request.build_opener(_NoRedirect).open(url, timeout=30) as response:
        # One read may return less than it asks for: read to the end.
        while chunk := response.read(64 * 1024):
            size += len(chunk)
            if size > MAX_PACKED:
                raise Refused(f"serves more than {MAX_PACKED} bytes")
            chunks.append(chunk)
        promised = response.headers.get("Content-Length")
    if promised is not None and promised != str(size):
        raise Refused(f"ended after {size} of the {promised} bytes it announced")
    return b"".join(chunks)


def parse(data: bytes, mcp: str) -> Served:
    """The skills of `data`, which must be the bundle of the home whose MCP address is `mcp`."""
    files = _files(data)
    roots = {parts[0] for parts in files}
    if len(roots) != 1:
        raise Refused(f"holds {len(roots)} top folders, not one marketplace folder")
    (root,) = roots

    named = set()
    for parts, body in files.items():
        if len(parts) == 4 and parts[1] == "plugins" and parts[3] == ".mcp.json":
            named |= _addresses(body)
    if named != {mcp}:
        raise Refused(f"is the bundle of {sorted(named)}, not of {mcp}")

    folders: dict[str, tuple[str, set[str]]] = {}
    for parts in files:
        if len(parts) >= 6 and parts[1] == "plugins" and parts[3] == "skills":
            plugin, skill = parts[2], parts[4]
            if folders.setdefault(skill, (plugin, set()))[0] != plugin:
                raise Refused(f"holds a skill named {skill} in two plugins")
            folders[skill][1].add("/".join(parts[5:]))

    skills, left_out = {}, {}
    for skill, (plugin, inside) in sorted(folders.items()):
        if not SKILL_NAME.fullmatch(skill) or WINDOWS_RESERVED.fullmatch(skill):
            raise Refused(f"holds a skill named {skill!r}, which is not a folder name this plugin writes")
        if inside != {SKILL}:
            left_out[skill] = sorted(inside - {SKILL})
            continue
        body = files[(root, "plugins", plugin, "skills", skill, SKILL)]
        if _front_matter_name(body) != skill:
            raise Refused(f"holds a {skill}/{SKILL} without UTF-8 front matter naming {skill}")
        skills[skill] = body
    if not skills:
        raise Refused("holds no skill this plugin takes")
    return Served(skills, left_out)


def _files(data: bytes) -> dict[tuple[str, ...], bytes]:
    """Each file of the archive `data`, by its path's parts."""
    files: dict[tuple[str, ...], bytes] = {}
    try:
        with tarfile.open(fileobj=io.BytesIO(_gunzip(data)), mode="r:") as tar:
            for member in tar:
                path = PurePosixPath(member.name)
                if path.is_absolute() or ".." in path.parts:
                    raise Refused(f"holds {member.name}, which points outside the bundle")
                if member.isdir():
                    continue
                if not member.isfile() or member.issparse():
                    raise Refused(f"holds {member.name}, which is not a plain file")
                if not path.parts:
                    raise Refused(f"holds a file named {member.name!r}, which has no name")
                if path.parts in files:
                    raise Refused(f"holds {member.name} twice")
                reader = tar.extractfile(member)
                if reader is None:
                    raise Refused(f"holds {member.name}, which cannot be read as a file")
                files[path.parts] = reader.read()
    except (tarfile.TarError, OSError, EOFError) as err:
        raise Refused(f"is not a readable tar: {err}") from err
    return files


def _gunzip(data: bytes) -> bytes:
    """The one gzip member `data` holds, unpacked to at most `MAX_UNPACKED` bytes."""
    gzip = zlib.decompressobj(16 + zlib.MAX_WBITS)
    try:
        unpacked = gzip.decompress(data, MAX_UNPACKED + 1)
    except zlib.error as err:
        raise Refused(f"is not a readable .tar.gz: {err}") from err
    if len(unpacked) > MAX_UNPACKED:
        raise Refused(f"unpacks to more than {MAX_UNPACKED} bytes")
    if not gzip.eof or gzip.unused_data:
        raise Refused("is not one whole gzip member")
    return unpacked


def _addresses(body: bytes) -> set[str]:
    """The addresses a served `.mcp.json` names."""
    try:
        return {str(server["url"]) for server in json.loads(body)["mcpServers"].values()}
    except (ValueError, KeyError, TypeError, AttributeError) as err:
        raise Refused(f"holds a .mcp.json that names no address: {err!r}") from err


def _front_matter_name(body: bytes) -> str | None:
    """The `name` a `SKILL.md`'s front matter gives, if it is UTF-8 and gives exactly one."""
    try:
        lines = body.decode("utf-8").split("\n")
    except UnicodeDecodeError:
        return None
    if lines[0].strip() != "---":
        return None
    names = []
    for line in lines[1:]:
        if line.strip() == "---":
            return names[0] if len(names) == 1 else None
        key, colon, value = line.partition(":")
        if colon and key.strip() == "name":
            names.append(value.split(" #")[0].strip().strip("'\""))
    return None


def tree(folder: Path) -> dict[str, bytes]:
    """Each file and link below `folder`, by its path relative to it; a link as where it points."""
    if not folder.exists():
        return {}
    return {
        p.relative_to(folder).as_posix(): b"-> " + str(p.readlink()).encode() if p.is_symlink() else p.read_bytes()
        for p in folder.rglob("*")
        if p.is_symlink() or p.is_file()
    }


def changes(before: dict[str, bytes], served: Served) -> list[str]:
    """What taking `served` changes in a `skills/` that holds `before`, a line per skill."""
    had: dict[str, dict[str, bytes]] = {}
    for path, body in before.items():
        had.setdefault(path.split("/")[0], {})[path] = body
    lines = []
    for name in sorted(had.keys() | served.skills.keys()):
        if name not in served.skills:
            lines.append(f"- `{name}`: removed")
        elif name not in had:
            lines.append(f"- `{name}`: added")
        elif had[name] != {f"{name}/{SKILL}": served.skills[name]}:
            lines.append(f"- `{name}`: changed")
    return lines


def write(root: Path, served: Served) -> str | None:
    """Make `root`'s `skills/` the served skills: the new version if that changed them."""
    skills = root / "skills"
    if not changes(tree(skills), served):
        return None
    version, manifests = raised_patch(root)
    taken = root / "skills.taken"
    shutil.rmtree(taken, ignore_errors=True)
    for name, body in served.skills.items():
        (taken / name).mkdir(parents=True)
        (taken / name / SKILL).write_bytes(body)
    shutil.rmtree(skills, ignore_errors=True)
    taken.rename(skills)
    for manifest, text in manifests.items():
        manifest.write_text(text)
    return version


def raised_patch(root: Path) -> tuple[str, dict[Path, str]]:
    """The patch version above the one every `.*-plugin/plugin.json` and `server.json` carry, and
    each file's text with it. It writes nothing, so manifests that disagree leave the plugin as
    it was."""
    files = sorted(root.glob(".*-plugin/plugin.json")) + [root / "server.json"]
    versions = {json.loads(f.read_text())["version"] for f in files}
    old = versions.pop() if len(versions) == 1 else ""
    parts = VERSION.fullmatch(old)
    if parts is None:
        raise SystemExit(f"the manifests carry the versions {sorted(versions | {old})}, not one x.y.z")
    major, minor, patch = parts.groups()
    new = f"{major}.{minor}.{int(patch) + 1}"
    field = f'"version": "{old}"'
    texts = {}
    for f in files:
        text = f.read_text()
        if text.count(field) != 1:
            raise SystemExit(f"{f.relative_to(root)} does not spell its version once as {field}")
        texts[f] = text.replace(field, f'"version": "{new}"')
    return new, texts


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Take the skills app.proxiima.ai serves into skills/.")
    parser.add_argument("mode", choices=["write", "check"])
    mode = parser.parse_args(argv).mode
    mcp = mcp_url(ROOT)
    url = archive_url(mcp)
    try:
        served = parse(fetch(url), mcp)
    except Refused as refusal:
        print(f"{url} {refusal}", file=sys.stderr)
        return 2
    except (OSError, http.client.HTTPException) as err:
        print(f"{url} could not be read: {err!r}", file=sys.stderr)
        return 2
    lines = changes(tree(ROOT / "skills"), served)
    if mode == "check":
        if not lines:
            print(f"skills/ holds the skills {url} serves.")
            return 0
        print(f"skills/ is not what {url} serves. Taking it would change:", *lines, sep="\n", file=sys.stderr)
        return 1
    version = write(ROOT, served)
    print(f"The skills {url} serves.\n")
    print(*lines or ["- none changed"], sep="\n")
    if served.left_out:
        kept = ", ".join(f"`{name}` ({', '.join(inside)})" for name, inside in served.left_out.items())
        print(f"\nLeft in the home's bundle, since their folders hold more than {SKILL}: {kept}.")
    if version:
        print(f"\nVersion {version}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
