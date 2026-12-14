"""Tests of `skills.py`: what it takes from a served bundle, what it refuses, and what it writes."""

from __future__ import annotations

import http.server
import io
import json
import tarfile
import tempfile
import threading
import unittest
from pathlib import Path
from unittest import mock

import skills

MCP = "https://home.example/mcp"
SKILL_MD = skills.SKILL


def skill(name: str) -> bytes:
    return f"---\nname: {name}\ndescription: Use when testing.\n---\n\n# {name}\n".encode()


def bundle(files: dict[str, bytes], links: dict[str, str] | None = None, mcp: str = MCP) -> bytes:
    """A home's bundle holding its `.mcp.json` for `mcp`, `files` and symbolic `links`."""
    files = {"m/plugins/home/.mcp.json": json.dumps({"mcpServers": {"p": {"type": "http", "url": mcp}}}).encode(), **files}
    out = io.BytesIO()
    with tarfile.open(fileobj=out, mode="w:gz") as tar:
        for name, body in files.items():
            info = tarfile.TarInfo(name)
            info.size = len(body)
            tar.addfile(info, io.BytesIO(body))
        for name, target in (links or {}).items():
            info = tarfile.TarInfo(name)
            info.type = tarfile.SYMTYPE
            info.linkname = target
            tar.addfile(info)
    return out.getvalue()


SERVED = {
    "m/plugins/home/skills/recall/SKILL.md": skill("recall"),
    "m/plugins/home/skills/talk/SKILL.md": skill("talk"),
    "m/plugins/home/skills/talk/talk.py": b"print()\n",
    "m/plugins/home/hooks/hooks.json": b"{}",
    "m/plugins/goals/skills/goals/SKILL.md": skill("goals"),
}


class Takes(unittest.TestCase):
    def test_a_name_may_carry_a_comment(self):
        body = b"---\nname: recall # memory\n---\n"
        served = skills.parse(bundle({**SERVED, "m/plugins/home/skills/recall/SKILL.md": body}), MCP)
        self.assertEqual(served.skills["recall"], body)

    def test_takes_each_skill_that_is_its_skill_md_alone(self):
        served = skills.parse(bundle(SERVED), MCP)
        self.assertEqual(served.skills, {"goals": skill("goals"), "recall": skill("recall")})
        self.assertEqual(served.left_out, {"talk": ["talk.py"]})

    def test_the_archive_is_beside_the_mcp_address(self):
        self.assertEqual(skills.archive_url(MCP), "https://home.example/plugin.tar.gz")


class Refuses(unittest.TestCase):
    def refused(self, data: bytes, says: str):
        with self.assertRaises(skills.Refused) as refusal:
            skills.parse(data, MCP)
        self.assertIn(says, str(refusal.exception))

    def test_a_link(self):
        self.refused(bundle(SERVED, links={"m/plugins/home/skills/recall/more.md": "/etc/passwd"}), "not a plain file")

    def test_a_path_out_of_the_bundle(self):
        self.refused(bundle({**SERVED, "m/../x/SKILL.md": b""}), "outside the bundle")

    def test_an_absolute_path(self):
        self.refused(bundle({**SERVED, "/m/plugins/home/skills/x/SKILL.md": skill("x")}), "outside the bundle")

    def test_the_bundle_of_another_home(self):
        self.refused(bundle(SERVED, mcp="https://other.example/mcp"), "not of")

    def test_one_skill_name_in_two_plugins(self):
        self.refused(bundle({**SERVED, "m/plugins/goals/skills/recall/SKILL.md": skill("recall")}), "in two plugins")

    def test_a_skill_md_naming_another_skill(self):
        self.refused(bundle({**SERVED, "m/plugins/home/skills/forget/SKILL.md": skill("recall")}), "naming forget")

    def test_a_skill_name_this_plugin_does_not_write(self):
        self.refused(bundle({**SERVED, "m/plugins/home/skills/Bad Name/SKILL.md": skill("Bad Name")}), "folder name")

    def test_a_skill_md_naming_two_skills(self):
        body = b"---\nname: recall\nname: goals\n---\n"
        self.refused(bundle({**SERVED, "m/plugins/home/skills/recall/SKILL.md": body}), "naming recall")

    def test_a_bad_name_on_a_skill_it_leaves_out(self):
        files = {"m/plugins/home/skills/Bad Name/SKILL.md": skill("x"), "m/plugins/home/skills/Bad Name/run.py": b""}
        self.refused(bundle({**SERVED, **files}), "folder name")

    def test_a_skill_name_windows_reserves(self):
        self.refused(bundle({**SERVED, "m/plugins/home/skills/con/SKILL.md": skill("con")}), "folder name")

    def test_a_sparse_file(self):
        out = io.BytesIO()
        with tarfile.open(fileobj=out, mode="w:gz", format=tarfile.GNU_FORMAT) as tar:
            info = tarfile.TarInfo("m/plugins/home/skills/recall/SKILL.md")
            info.type = tarfile.GNUTYPE_SPARSE
            tar.addfile(info, io.BytesIO(b""))
        self.refused(out.getvalue(), "not a plain file")

    def test_a_file_without_a_name(self):
        self.refused(bundle({**SERVED, ".": b"x"}), "has no name")

    def test_a_skill_name_longer_than_a_skill_name(self):
        long = "a" * 65
        self.refused(bundle({**SERVED, f"m/plugins/home/skills/{long}/SKILL.md": skill(long)}), "folder name")

    def test_no_skill_to_take(self):
        self.refused(bundle({"m/plugins/home/skills/talk/talk.py": b""}), "no skill")

    def test_two_top_folders(self):
        self.refused(bundle({**SERVED, "n/plugins/home/skills/x/SKILL.md": skill("x")}), "top folders")

    def test_what_is_no_tar_gz(self):
        self.refused(b"<html>sign in</html>", "not a readable .tar.gz")

    def test_a_cut_off_bundle(self):
        data = bundle(SERVED)
        self.refused(data[: len(data) // 2], "not one whole gzip member")

    def test_bytes_after_the_bundle(self):
        self.refused(bundle(SERVED) + b"more", "not one whole gzip member")

    def test_metadata_that_unpacks_past_the_limit(self):
        out = io.BytesIO()
        with tarfile.open(fileobj=out, mode="w:gz", format=tarfile.PAX_FORMAT) as tar:
            info = tarfile.TarInfo("m/plugins/home/skills/recall/SKILL.md")
            info.pax_headers = {"comment": "x" * 4096}
            info.size = len(skill("recall"))
            tar.addfile(info, io.BytesIO(skill("recall")))
        with mock.patch.object(skills, "MAX_UNPACKED", 2048):
            self.refused(out.getvalue(), "unpacks to more than 2048 bytes")

    def test_more_than_it_may_unpack_to(self):
        with mock.patch.object(skills, "MAX_UNPACKED", 10):
            self.refused(bundle(SERVED), "unpacks to more than")


class Fetches(unittest.TestCase):
    """The bundle is read from the address itself, and no more of it than it may weigh."""

    def serve(self, status: int, body: bytes, announced: int | None = None) -> str:
        class Handler(http.server.BaseHTTPRequestHandler):
            def do_GET(self):  # noqa: N802
                self.send_response(status)
                self.send_header("Location", "https://elsewhere.example/plugin.tar.gz")
                if announced is not None:
                    self.send_header("Content-Length", str(announced))
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, format, *args):  # noqa: A002
                del format, args

        server = http.server.HTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        return f"http://127.0.0.1:{server.server_port}/plugin.tar.gz"

    def test_refuses_a_redirect(self):
        with self.assertRaisesRegex(skills.Refused, "302 towards https://elsewhere.example"):
            skills.fetch(self.serve(302, b""))

    def test_refuses_a_download_that_ends_early(self):
        with self.assertRaisesRegex(skills.Refused, "ended after 10 of the 20 bytes"):
            skills.fetch(self.serve(200, b"x" * 10, announced=20))

    def test_refuses_more_than_it_may_weigh(self):
        with mock.patch.object(skills, "MAX_PACKED", 10), self.assertRaisesRegex(skills.Refused, "more than 10 bytes"):
            skills.fetch(self.serve(200, b"x" * 11))


class Writes(unittest.TestCase):
    def plugin(self) -> Path:
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        for folder in (".claude-plugin", ".codex-plugin"):
            (root / folder).mkdir()
            (root / folder / "plugin.json").write_text('{\n  "name": "p",\n  "version": "1.0.2"\n}\n')
        (root / ".claude-plugin" / "marketplace.json").write_text('{"plugins": []}\n')
        (root / "server.json").write_text('{\n  "version": "1.0.2",\n  "sizes": ["1"]\n}\n')
        (root / "skills" / "recall").mkdir(parents=True)
        (root / "skills" / "recall" / SKILL_MD).write_bytes(b"old")
        (root / "skills" / "gone").mkdir()
        (root / "skills" / "gone" / SKILL_MD).write_bytes(skill("gone"))
        return root

    def test_makes_skills_the_served_ones_and_raises_every_version_once(self):
        root, served = self.plugin(), skills.parse(bundle(SERVED), MCP)
        self.assertEqual(
            skills.changes(skills.tree(root / "skills"), served),
            ["- `goals`: added", "- `gone`: removed", "- `recall`: changed"],
        )
        self.assertEqual(skills.write(root, served), "1.0.3")
        self.assertEqual(skills.tree(root / "skills"), {"goals/SKILL.md": skill("goals"), "recall/SKILL.md": skill("recall")})
        self.assertEqual((root / "server.json").read_text(), '{\n  "version": "1.0.3",\n  "sizes": ["1"]\n}\n')
        for folder in (".claude-plugin", ".codex-plugin"):
            self.assertIn('"version": "1.0.3"', (root / folder / "plugin.json").read_text())
        self.assertEqual((root / ".claude-plugin" / "marketplace.json").read_text(), '{"plugins": []}\n')
        self.assertIsNone(skills.write(root, served))
        self.assertIn('"version": "1.0.3"', (root / "server.json").read_text())

    def test_a_file_added_by_hand_is_a_change(self):
        root, served = self.plugin(), skills.parse(bundle(SERVED), MCP)
        skills.write(root, served)
        (root / "skills" / "goals" / "notes.md").write_text("by hand")
        self.assertEqual(skills.changes(skills.tree(root / "skills"), served), ["- `goals`: changed"])

    def test_a_link_added_by_hand_is_a_change(self):
        root, served = self.plugin(), skills.parse(bundle(SERVED), MCP)
        skills.write(root, served)
        (root / "skills" / "extra").symlink_to("../.claude-plugin")
        self.assertEqual(skills.changes(skills.tree(root / "skills"), served), ["- `extra`: removed"])
        skills.write(root, served)
        self.assertFalse((root / "skills" / "extra").is_symlink())

    def test_versions_that_disagree_leave_the_plugin_as_it_was(self):
        root = self.plugin()
        (root / "server.json").write_text('{"version": "1.0.1"}\n')
        before = skills.tree(root)
        with self.assertRaisesRegex(SystemExit, "not one x.y.z"):
            skills.write(root, skills.parse(bundle(SERVED), MCP))
        self.assertEqual(skills.tree(root), before)


if __name__ == "__main__":
    unittest.main()
