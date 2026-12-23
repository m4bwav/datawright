"""SKILL.md is a short guide. Every command has help texts, a row in a table there and a section of notes; every example runs."""
import argparse
import contextlib
import importlib.util
import io
import json
import re
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "datawright"
spec = importlib.util.spec_from_file_location("dw_guide", SKILL / "scripts" / "dw.py")
dw = importlib.util.module_from_spec(spec)
spec.loader.exec_module(dw)


def parsers():
    """Every subcommand's parser and help line, caught while main() builds them."""
    found, add = {}, argparse._SubParsersAction.add_parser

    def catch(self, name, **kw):
        found[name] = (add(self, name, **kw), kw.get("help"))
        return found[name][0]

    argparse._SubParsersAction.add_parser = catch
    try:
        with contextlib.redirect_stdout(io.StringIO()), contextlib.suppress(SystemExit):
            dw.main(["--help"])
    finally:
        argparse._SubParsersAction.add_parser = add
    return found


def about(*words):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = dw.main(["about", *words])
    return code, out.getvalue(), err.getvalue()


def slug(heading):
    return re.sub(r"[^a-z0-9 _-]", "", heading.lower()).replace(" ", "-")


COMMANDS = parsers()
GUIDE = (SKILL / "SKILL.md").read_text(encoding="utf-8")
PAGES = {p.name: p.read_text(encoding="utf-8") for p in sorted((SKILL / "references").glob("*.md"))}
NOTES = dw.note_sections(SKILL / "references")


class SkillGuide(unittest.TestCase):
    def test_the_guide_stays_short(self):
        """It is loaded at every use; at 45 KB it cost more than the task, and some agents cut it off."""
        self.assertLess(len(GUIDE.encode("utf-8")), 12000)

    def test_every_command_and_option_has_a_help_text(self):
        for name, (parser, line) in COMMANDS.items():
            with self.subTest(command=name):
                self.assertTrue(line, "no help line")
                self.assertEqual([], [a.dest for a in parser._actions if not a.help])

    def test_every_command_has_a_row_and_notes_on_the_page_the_table_names(self):
        rows, page = {}, None
        for line in GUIDE.splitlines():
            if line.startswith("## "):
                m = re.search(r"\(references/([a-z-]+\.md)\)", line)
                page = m and m.group(1)
            m = re.match(r"\| [^|`]+ \| `([a-z-]+)", line)
            if m:
                rows[m.group(1)] = page
        self.assertEqual(sorted(set(COMMANDS) - {"about"}), sorted(rows))
        for name, page in rows.items():
            with self.subTest(command=name):
                self.assertEqual([page], [p for p, h, _ in NOTES if h == name])

    def test_flags_in_the_guide_and_the_notes_exist(self):
        for name, text in {"SKILL.md": GUIDE, **PAGES}.items():
            if name == "bulk-snapshots.md":
                continue
            for code in re.findall(r"`(?:DW )?([a-z-]+ [^`]*)`", text):
                cmd, *rest = code.split()
                if cmd not in COMMANDS:
                    continue
                known = set(COMMANDS[cmd][0]._option_string_actions)
                with self.subTest(page=name, code=code[:80]):
                    self.assertEqual([], [f for f in re.findall(r"(?<![\w-])--[a-z][a-z-]*", " ".join(rest)) if f not in known])

    def test_links_lead_somewhere(self):
        for name, text in {"SKILL.md": GUIDE, **{"references/" + p: t for p, t in PAGES.items()}}.items():
            base = (SKILL / name).parent
            for target in re.findall(r"\]\((?!https?:)([^)\s]+)\)", text):
                file, _, anchor = target.partition("#")
                page = (base / file) if file else SKILL / name
                with self.subTest(page=name, link=target):
                    self.assertTrue(page.exists())
                    if anchor:
                        heads = re.findall(r"(?m)^#+ (.+)$", page.read_text(encoding="utf-8"))
                        self.assertIn(anchor, [slug(h) for h in heads])

    def test_about_prints_one_section(self):
        code, out, _ = about("fd")
        self.assertEqual(0, code)
        self.assertTrue(out.startswith("# fd (references/files.md)"))
        self.assertNotIn("Spelling variants", out)
        self.assertIn("Leak test", about("score", "a", "model")[1])
        self.assertEqual(["# corr", "# bins"], re.findall(r"(?m)^# \w+", about("corr", "bins")[1]))
        code, out, _ = about()
        self.assertEqual(0, code)
        for name in set(COMMANDS) - {"about"}:
            self.assertRegex(out, r"[ ,]%s(,|\n)" % re.escape(name))

    def test_about_says_what_it_does_not_know(self):
        code, out, err = about("hedonics")
        self.assertEqual((2, ""), (code, out))
        self.assertIn("did you mean hedonic", err)

    def test_a_value_that_starts_with_a_minus_is_read(self):
        """Python 3.10 to 3.13 took --benefit -1,10,0,0 for another option."""
        with tempfile.TemporaryDirectory() as d:
            file = Path(d) / "scored.csv"
            file.write_text("s,y\n0.9,1\n0.8,0\n0.2,0\n0.7,1\n0.1,0\n", encoding="utf-8")
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                dw.main(["lift", str(file), "--score", "s", "--label", "y", "--benefit", "-1,10,0,0"])
        self.assertIn("best cut-off", out.getvalue())

    def test_the_skill_carries_the_plugins_version(self):
        version = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))["version"]
        self.assertIn(f'version: "{version}"', GUIDE.split("\n---", 1)[0])


if __name__ == "__main__":
    unittest.main()
