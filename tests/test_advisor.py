"""Run with: python3 -m unittest discover tests"""

import io
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock
from xml.dom import minidom

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "skills" / "crisis-advisor"
sys.path[:0] = [str(SKILL / "scripts"), str(ROOT / "tools")]
import advisor  # noqa: E402
import card  # noqa: E402
import seal  # noqa: E402


class GameTest(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        os.environ["CRISIS_ADVISOR_HOME"] = self.folder.name
        self.addCleanup(os.environ.pop, "CRISIS_ADVISOR_HOME")
        no_browser = mock.patch.object(card, "converters", return_value=())
        no_browser.start()  # keep cards as SVG: starting a browser for each is slow
        self.addCleanup(no_browser.stop)

    def run_ok(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = advisor.main(list(args))
        self.assertEqual(code, 0, err.getvalue())
        return out.getvalue()

    def run_error(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = advisor.main(list(args))
        self.assertEqual(code, 2)
        self.assertEqual(out.getvalue(), "")
        return err.getvalue()

    def play(self, case, forecasts=("20", "30", "40"), guess=("--none",)):
        shown = self.run_ok("new", "--case", case)
        for forecast in forecasts:
            shown += self.run_ok("ask", "1") + self.run_ok("advise", "A")
            shown += self.run_ok("forecast", forecast)
        return shown, self.run_ok("guess", *guess)

    def career(self):
        return json.loads((Path(self.folder.name) / "career.json").read_text("utf-8"))

    def test_every_case_plays_through_without_leaking(self):
        for name in advisor.case_ids():
            with self.subTest(name):
                shown, reveal = self.play(name)
                case = advisor.load_case(name)
                self.assertNotIn(case["reveal"]["name"], shown)
                self.assertFalse(advisor.recognised(shown, case["reveal"]["recognised_by"]))
                self.assertIn(case["reveal"]["name"], reveal)
                self.assertFalse((Path(self.folder.name) / "game.json").exists())
        self.assertIn("Every case has been played", self.run_error("new"))

    def test_wrong_reports_are_corrected_only_in_the_reveal(self):
        for name in advisor.case_ids():
            with self.subTest(name):
                items = advisor.load_case(name)["reveal"].get("misjudged", [])
                shown, reveal = self.play(name)
                self.assertEqual("misreported or misjudged" in reveal, bool(items))
                for item in items:
                    self.assertNotIn(item["text"], shown)
                    self.assertIn(item["text"], reveal)
                    self.assertIn(item.get("told", ""), reveal)

    def test_corrected_report_must_have_been_shown(self):
        case = advisor.load_case("the-guest")
        self.assertEqual(list(seal.problems(case)), [])
        case["reveal"]["misjudged"] = [{"evidence": "documented", "told": "Never said.", "text": "x"}]
        self.assertIn("no briefing or answer says", " ".join(seal.problems(case)))

    def test_score(self):
        self.assertAlmostEqual(advisor.brier([50, 50, 50], 1), 0.25)
        self.assertAlmostEqual(advisor.brier([0], 1), 1)
        self.assertAlmostEqual(advisor.brier([20, 40], 0), (0.04 + 0.16) / 2)

    def test_recognised_crisis_is_left_out_of_the_record(self):
        # Taken from the case, so that this file gives no crisis away.
        name = advisor.load_case("the-cold-islands")["reveal"]["name"]
        _, reveal = self.play("the-cold-islands", guess=name.split())
        self.assertIn("No duel this time", reveal)
        self.assertFalse(self.career()[0]["counted"])
        self.assertIsNone(self.career()[0]["rival"])
        self.assertIn("No scored crises yet", self.run_ok("career"))

    def test_wrong_guess_counts(self):
        self.play("the-cold-islands", guess=("Atlantis", "1700"))
        self.assertTrue(self.career()[0]["counted"])
        self.assertIn("Duels with the AI", self.run_ok("career"))

    def test_replay_is_not_recorded_twice(self):
        self.play("the-guest")
        _, reveal = self.play("the-guest")
        self.assertIn("this was a replay", reveal)
        self.assertEqual(len(self.career()), 1)

    def test_calibration_counts_the_edges(self):
        games = [{"forecasts": [0, 20, 100], "outcome": 1}]
        rows = list(advisor.calibration(games))
        self.assertEqual([r.split("|")[1].strip() for r in rows], ["0–20%", "20–40%", "80–100%"])

    def test_two_questions_per_stage(self):
        self.run_ok("new", "--case", "the-guest")
        self.run_ok("ask", "1")
        self.run_ok("ask", "2")
        self.run_ok("ask", "2")  # asking again shows the answer and costs nothing
        self.assertIn("No time left", self.run_error("ask", "3"))

    def test_questions_can_be_asked_together(self):
        self.run_ok("new", "--case", "the-guest")
        self.assertIn("only 2 more", self.run_error("ask", "1", "2", "3"))
        self.assertIn("Questions left at this stage: 0", self.run_ok("ask", "1", "3"))

    def test_host_is_reminded_not_to_hint_until_the_reveal(self):
        shown, reveal = self.play("the-guest")
        self.assertEqual(shown.count(advisor.NO_HINTS), 10)  # every command but the last
        self.assertNotIn(advisor.NO_HINTS, reveal)

    def test_card_has_no_spoilers_and_cannot_break_the_reveal(self):
        case = advisor.load_case("the-guest")
        drawn = []
        with mock.patch.object(card, "save", lambda f, n, picture: drawn.append(picture)):
            self.play("the-guest")
        for word in (case["reveal"]["name"], *case["reveal"]["who"].values()):
            self.assertNotIn(word, drawn[0])
        minidom.parseString(drawn[0])
        with mock.patch.object(card, "save", side_effect=OSError):
            _, reveal = self.play("the-guest")
        self.assertIn(case["reveal"]["name"], reveal)

    def test_order_and_input_are_enforced(self):
        self.assertIn("No game in progress", self.run_error("status"))
        self.run_ok("new", "--case", "the-guest")
        self.assertIn("already in progress", self.run_error("new"))
        self.assertIn("Advice comes first", self.run_error("forecast", "10"))
        self.assertIn("No option", self.run_error("advise", "Z"))
        self.assertIn("Not yet", self.run_error("guess", "--none"))
        self.run_ok("advise", "other")
        for bad in ("101", "nan", "likely"):
            self.assertIn("from 0 to 100", self.run_error("forecast", bad))
        self.run_ok("forecast", "35%")

    def test_damaged_save_is_reported_and_kept(self):
        save = Path(self.folder.name) / "career.json"
        save.write_text("{oops", encoding="utf-8")
        self.assertIn("damaged", self.run_error("career"))
        self.assertEqual(save.read_text(encoding="utf-8"), "{oops")

    def test_falls_back_to_workspace_when_home_is_unwritable(self):
        blocked = Path(self.folder.name) / "file"  # a file cannot contain a folder
        blocked.write_text("")
        workspace = Path(self.folder.name) / "work"
        workspace.mkdir()
        env = {k: v for k, v in os.environ.items() if k != "CRISIS_ADVISOR_HOME"}
        env.update(HOME=str(blocked), USERPROFILE=str(blocked))
        subprocess.run(
            [sys.executable, str(SKILL / "scripts" / "advisor.py"), "new"],
            cwd=workspace, env=env, check=True, capture_output=True,
        )
        self.assertTrue((workspace / ".crisis-advisor" / "game.json").exists())
        self.assertEqual((workspace / ".crisis-advisor" / ".gitignore").read_text(), "*\n")


class PackageTest(unittest.TestCase):
    def test_cases_are_sound_and_sealed(self):
        out = io.StringIO()
        with redirect_stdout(out):
            code = seal.main(check=True)
        self.assertEqual(code, 0, out.getvalue())

    def test_repository_shows_no_answers(self):
        """Players clone this repository, so readable files must not name a crisis."""
        groups = [g for c in advisor.case_ids() for g in advisor.load_case(c)["reveal"]["recognised_by"]]
        for path in ROOT.rglob("*"):
            inside = path.relative_to(ROOT).parts
            if inside[0] in ("cases", ".git") or path.suffix not in (".md", ".py", ".json", ".yaml", ".yml"):
                continue
            for number, line in enumerate(path.read_text("utf-8").splitlines(), 1):
                self.assertFalse(advisor.recognised(line, groups), f"{path}:{number}")

    def test_sealed_cases_do_not_show_plain_text(self):
        for path in advisor.CASES.glob("*.case"):
            case = advisor.unseal(path.read_text("ascii"))
            self.assertNotIn(case["reveal"]["name"], path.read_text("ascii"))

    def test_skill_file_meets_the_limits(self):
        text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        header, body = text.split("---\n", 2)[1:]
        fields = dict(re.findall(r"^(\w[\w-]*): (.+)$", header, re.M))
        self.assertEqual(fields["name"], SKILL.name)
        self.assertLessEqual(len(fields["description"]), 1024)
        self.assertLessEqual(len(fields["compatibility"]), 500)
        self.assertLess(len(body.encode("utf-8")), 24000)  # Antigravity cuts longer bodies
        self.assertLess(body.count("\n"), 500)

    def test_versions_agree(self):
        manifests = [ROOT / d / "plugin.json" for d in
                     (".claude-plugin", ".codex-plugin", ".antigravity-plugin")]
        versions = {json.loads(p.read_text("utf-8"))["version"] for p in manifests}
        skill = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        versions.add(re.search(r'version: "(.+)"', skill).group(1))
        self.assertEqual(len(versions), 1, versions)


if __name__ == "__main__":
    unittest.main()
