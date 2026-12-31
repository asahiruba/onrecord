"""Tests for onrecord. Standard library only: `python3 -m unittest discover -s tests`."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import onrecord  # noqa: E402

TOOL = str(ROOT / "onrecord.py")
HAVE_GIT = shutil.which("git") is not None

WORK = """---
id: {id}
type: work
title: Add outlier filter
by: {{tool: Claude Code, model: test}}
date: 2026-01-31T09:15+09:00
topic_title: Demo topic
---
## Request
Filter outliers.
## Done
Wrote the filter.
## Verified
- Ran it on 100 rows; 1 row removed.
## Unverified
- Behaviour on the full data set.
## Open
- Apply it to all files.
"""

DECISION = """---
id: {id}
type: decision
title: Use method A
by: {{tool: Claude Code, model: test}}
date: 2026-01-31T09:30+09:00
refs: [{refs}]
---
## Decision
Method A.
## Quote
> Go with A.
"""

REVIEW = """---
id: {id}
type: review
title: Review of the filter
by: {{tool: ChatGPT}}
date: 2026-01-31T10:00+09:00
refs: [{refs}]
---
## Findings
1. [major] The threshold is hard-coded.
2. [minor] No test.
"""

CHECKPOINT = """---
id: {id}
type: checkpoint
title: Wrap-up
by: {{tool: Claude Code, model: test}}
date: 2026-01-31T11:00+09:00
---
## State
Filter exists.
## Open
- Full run.
## Planned
{planned}
"""

A, B, C, D, E = (
    "20260131T0915-aaaa", "20260131T0930-bbbb", "20260131T1000-cccc",
    "20260131T1100-dddd", "20260131T1200-eeee",
)


def run(args, cwd, env=None):
    full = dict(os.environ)
    full.pop("GITHUB_ACTIONS", None)
    full.update(env or {})
    res = subprocess.run([sys.executable, TOOL] + args, cwd=str(cwd), env=full,
                         stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    return res.returncode, res.stdout.decode("utf-8"), res.stderr.decode("utf-8")


def git(cwd, *args):
    subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.com",
                    "-c", "commit.gpgsign=false"] + list(args),
                   cwd=str(cwd), check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)


class Base(unittest.TestCase):
    lang = "en"
    use_git = False

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="onrecord-test-"))
        self.addCleanup(shutil.rmtree, str(self.tmp), True)
        if self.use_git:
            git(self.tmp, "init", "-q")
        code, out, err = run(["init", ".", "--lang", self.lang], self.tmp)
        self.assertEqual(code, 0, err)

    def put(self, topic, eid, text, suffix=".md"):
        path = self.tmp / "record" / topic / (eid + suffix)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def check(self, *extra):
        code, out, err = run(["check", "--json"] + list(extra), self.tmp)
        data = json.loads(out)
        return code, data

    def codes(self):
        return sorted(f["code"] for f in self.check()[1]["findings"])


class ParserTest(unittest.TestCase):
    def test_front_matter_subset(self):
        text = (
            "---\n"
            "id: 20260131T0915-k3p9\n"
            "title: A title: with a colon\n"
            "by: {tool: Claude Code, model: claude-opus}\n"
            "refs: [20260131T0900-aaaa, 20260131T0901-bbbb]\n"
            "supersedes: []\n"
            "empty: null\n"
            "quoted: \"[not a list]\"\n"
            "artifacts:\n"
            "  - name: report\n"
            "    url: https://example.com/a?b=c\n"
            "  - {name: data, path: data/out.csv}\n"
            "---\n"
            "## Done\nbody\n"
        )
        meta, body, error = onrecord.parse_front_matter(text)
        self.assertIsNone(error)
        self.assertEqual(meta["title"], "A title: with a colon")
        self.assertEqual(meta["by"], {"tool": "Claude Code", "model": "claude-opus"})
        self.assertEqual(meta["refs"], ["20260131T0900-aaaa", "20260131T0901-bbbb"])
        self.assertEqual(meta["supersedes"], [])
        self.assertIsNone(meta["empty"])
        self.assertEqual(meta["quoted"], "[not a list]")
        self.assertEqual(meta["artifacts"][0], {"name": "report", "url": "https://example.com/a?b=c"})
        self.assertEqual(meta["artifacts"][1], {"name": "data", "path": "data/out.csv"})
        self.assertTrue(body.startswith("## Done"))

    def test_front_matter_nested_map_and_block_list(self):
        text = "---\nby:\n  tool: ChatGPT\n  model: gpt\nrefs:\n  - 20260131T0900-aaaa\n  - 20260131T0901-bbbb\n---\n"
        meta, _, error = onrecord.parse_front_matter(text.replace("\n", "\r\n"))
        self.assertIsNone(error)
        self.assertEqual(meta["by"], {"tool": "ChatGPT", "model": "gpt"})
        self.assertEqual(meta["refs"], ["20260131T0900-aaaa", "20260131T0901-bbbb"])

    def test_front_matter_errors(self):
        self.assertIsNotNone(onrecord.parse_front_matter("no header")[2])
        self.assertIsNotNone(onrecord.parse_front_matter("---\nid: x\n")[2])
        self.assertIsNotNone(onrecord.parse_front_matter("---\nthis is not yaml\n---\n")[2])

    def test_sections_in_both_languages_and_fences(self):
        body = "## Verified\n- a\n```\n## Open\n```\n## 未確認\n- b\n## Something else\nx\n"
        sections, unknown = onrecord.parse_sections(body)
        self.assertIn("## Open", sections["verified"])
        self.assertEqual(sections["unverified"], "- b")
        self.assertNotIn("open", sections)
        self.assertEqual(unknown, ["Something else"])

    def test_items_and_none(self):
        self.assertEqual(onrecord.real_items("None."), [])
        self.assertEqual(onrecord.real_items("- なし"), [])
        self.assertEqual(onrecord.real_items("- one\n  more\n- two\n\nplain"), ["one more", "two", "plain"])

    def test_quotes(self):
        self.assertEqual(onrecord.quotes_in("> a\n> b\n\ntext\n> c\n"), ["a\nb", "c"])
        self.assertEqual(onrecord.quotes_in("> \n"), [])

    def test_secret_scan(self):
        hits = list(onrecord.scan_secrets("token ghp_" + "a" * 36 + "\npassword: <REDACTED>\npassword = hunter2hunter2\n"))
        self.assertEqual([(h[0], h[2]) for h in hits], [("error", 1), ("warning", 3)])


class RulesTest(Base):
    def test_clean_project_passes(self):
        self.put("demo", A, WORK.format(id=A))
        self.put("demo", B, DECISION.format(id=B, refs=A))
        self.put("demo", D, CHECKPOINT.format(id=D, planned="- Run on all files (%s)" % B))
        code, data = self.check()
        self.assertEqual(data["findings"], [])
        self.assertEqual(code, 0)
        self.assertEqual(data["entries"], 3)

    def test_e01_bad_header_fields(self):
        self.put("demo", A, WORK.format(id="20260131T0915-zzzz"))
        self.put("demo", B, DECISION.format(id=B, refs="").replace("type: decision", "type: verdict"))
        self.put("demo", C, "no front matter\n")
        self.put("demo", D, CHECKPOINT.format(id=D, planned="None").replace("date: 2026-01-31T11:00+09:00", "date: yesterday"))
        self.put("demo", E, WORK.format(id=E).replace("by: {tool: Claude Code, model: test}\n", ""))
        code, data = self.check()
        self.assertEqual(code, 1)
        texts = " ".join(f["text"] for f in data["findings"] if f["code"] == "E01")
        for needle in ("match the file name", "unknown type", "must start with", "ISO 8601", "`by`"):
            self.assertIn(needle, texts)

    def test_e01_duplicate_id_and_bad_topic(self):
        self.put("demo", A, WORK.format(id=A))
        self.put("other", A, WORK.format(id=A))
        self.put("Bad_Topic", B, WORK.format(id=B))
        texts = " ".join(f["text"] for f in self.check()[1]["findings"])
        self.assertIn("already used", texts)
        self.assertIn("lowercase", texts)

    def test_e02_missing_and_empty_sections(self):
        text = WORK.format(id=A).replace("## Unverified\n- Behaviour on the full data set.\n", "")
        text = text.replace("## Open\n- Apply it to all files.\n", "## Open\n\n")
        self.put("demo", A, text)
        findings = self.check()[1]["findings"]
        self.assertEqual(sorted(f["code"] for f in findings), ["E02", "E02"])
        self.assertIn("Unverified", findings[1]["text"] + findings[0]["text"])

    def test_e03_decision_needs_a_quote(self):
        self.put("demo", A, WORK.format(id=A))
        self.put("demo", B, DECISION.format(id=B, refs=A).replace("> Go with A.", "The user agreed."))
        self.assertEqual(self.codes(), ["E03"])

    def test_e04_quote_must_be_in_transcript(self):
        self.put("demo", A, WORK.format(id=A))
        self.put("demo", B, DECISION.format(id=B, refs=A))
        self.put("demo", B, "# Transcript\n\nHuman:\n> Go with\n> A.\n", suffix=".transcript.md")
        self.assertEqual(self.codes(), [])
        self.put("demo", C, DECISION.format(id=C, refs=A).replace("Go with A.", "Yes, ship it to production."))
        self.put("demo", C, "Human: maybe later\n", suffix=".transcript.md")
        self.assertEqual(self.codes(), ["E04"])

    def test_e05_planned_items_need_a_decision(self):
        self.put("demo", A, WORK.format(id=A))
        self.put("demo", B, DECISION.format(id=B, refs=A))
        planned = "- Approved thing (%s)\n- Unapproved thing\n- Cites work, not a decision (%s)" % (B, A)
        self.put("demo", D, CHECKPOINT.format(id=D, planned=planned))
        findings = self.check()[1]["findings"]
        self.assertEqual([f["code"] for f in findings], ["E05", "E05"])
        joined = " ".join(f["text"] for f in findings)
        self.assertIn("Unapproved thing", joined)
        self.assertIn("not a decision", joined)
        self.assertNotIn("Approved thing (", joined.replace("Unapproved", ""))

    def test_only_the_latest_checkpoint_is_checked_for_plans(self):
        self.put("demo", D, CHECKPOINT.format(id=D, planned="- Unapproved thing"))
        self.assertEqual(self.codes(), ["E05"])
        self.put("demo", E, CHECKPOINT.format(id=E, planned="None"))
        self.assertEqual(self.codes(), [])
        self.put("other", "20260131T1300-ffff", CHECKPOINT.format(id="20260131T1300-ffff", planned="- Other topic, unapproved"))
        self.assertEqual(self.codes(), ["E05"])

    def test_superseding_is_how_a_committed_mistake_is_fixed(self):
        self.put("demo", A, WORK.format(id=A))
        bad = DECISION.format(id=B, refs="20200101T0000-none").replace("> Go with A.", "The user agreed.")
        self.put("demo", B, bad)
        self.assertEqual(self.codes(), ["E03", "E06"])
        fixed = DECISION.format(id=C, refs=A).replace("refs: [%s]" % A, "refs: [%s]\nsupersedes: [%s]" % (A, B))
        self.put("demo", C, fixed)
        self.assertEqual(self.codes(), [])
        # a secret stays an error even in a superseded entry
        self.put("demo", B, bad + "key AKIA" + "ABCDEFGHIJKLMNOP\n")
        self.assertEqual(self.codes(), ["E08"])

    def test_e06_dangling_reference(self):
        self.put("demo", B, DECISION.format(id=B, refs="20200101T0000-none"))
        self.assertEqual(self.codes(), ["E06"])

    def test_e08_secret_is_an_error(self):
        self.put("demo", A, WORK.format(id=A).replace("Wrote the filter.", "Used key AKIA" + "ABCDEFGHIJKLMNOP" + "."))
        self.assertEqual(self.codes(), ["E08"])

    def test_e09_review_needs_a_target(self):
        self.put("demo", C, REVIEW.format(id=C, refs=""))
        self.assertEqual(self.codes(), ["E09"])
        self.put("demo", C, REVIEW.format(id=C, refs="").replace("refs: []", "target: src/filter.py"))
        self.assertEqual(self.codes(), [])

    def test_warnings_do_not_fail_unless_strict(self):
        self.put("demo", A, WORK.format(id=A))
        self.put("demo", "notes", "stray\n")
        code, data = self.check()
        self.assertEqual((code, data["errors"], data["warnings"]), (0, 0, 1))
        self.assertEqual(self.check("--strict")[0], 1)

    def test_artifact_warnings(self):
        text = WORK.format(id=A).replace("topic_title: Demo topic", "artifacts: [{name: out, path: missing.csv}]")
        self.put("demo", A, text)
        self.assertEqual(self.codes(), ["W02"])


class JapaneseTest(Base):
    lang = "ja"

    def test_japanese_headings_and_messages(self):
        text = (
            "---\nid: %s\ntype: work\ntitle: 外れ値の除外\nby: {tool: ChatGPT, model: test}\n"
            "date: 2026-01-31T09:15+09:00\n---\n"
            "## 依頼\n外れ値を除く。\n## 実施内容\n作成した。\n## 確認済み\n- 100行で実行した。\n"
            "## 未確認\nなし\n## 未解決\nなし\n" % A
        )
        self.put("demo", A, text)
        self.assertEqual(self.codes(), [])
        self.put("demo", B, "---\nid: %s\ntype: decision\ntitle: 方法A\nby: {tool: ChatGPT}\n"
                            "date: 2026-01-31T09:30+09:00\n---\n## 判断\n方法A。\n## 発言\nAでよいとのこと。\n" % B)
        findings = self.check()[1]["findings"]
        self.assertEqual([f["code"] for f in findings], ["E03"])
        self.assertIn("引用", findings[0]["text"])

    def test_japanese_setup_files(self):
        agents = (self.tmp / "AGENTS.md").read_text(encoding="utf-8")
        self.assertIn("追記専用", agents)
        self.assertIn("## 発言", agents)
        self.assertIn("記録形式", (self.tmp / ".onrecord" / "FORMAT.md").read_text(encoding="utf-8"))
        code, out, _ = run(["new", "work", "--topic", "demo", "--title", "試し", "--by", "Claude Code/x"], self.tmp)
        self.assertEqual(code, 0)
        self.assertIn("## 確認済み", (self.tmp / out.strip()).read_text(encoding="utf-8"))


class CommandsTest(Base):
    def test_init_is_idempotent_and_keeps_user_text(self):
        agents = self.tmp / "AGENTS.md"
        agents.write_text("# My rules\n\nKeep this.\n\n" + agents.read_text(encoding="utf-8") + "\nAnd this.\n", encoding="utf-8")
        before = agents.read_text(encoding="utf-8")
        code, out, _ = run(["init", "."], self.tmp)
        self.assertEqual(code, 0)
        self.assertIn("already up to date", out)
        self.assertEqual(agents.read_text(encoding="utf-8"), before)
        run(["init", ".", "--lang", "ja"], self.tmp)
        after = agents.read_text(encoding="utf-8")
        self.assertIn("Keep this.", after)
        self.assertIn("And this.", after)
        self.assertIn("追記専用", after)
        self.assertEqual(after.count(onrecord.BLOCK_START), 1)

    def test_init_adds_to_existing_agent_files(self):
        other = Path(tempfile.mkdtemp(prefix="onrecord-test-"))
        self.addCleanup(shutil.rmtree, str(other), True)
        (other / "AGENTS.md").write_text("# Existing\n", encoding="utf-8")
        (other / "CLAUDE.md").write_text("Be brief.\n", encoding="utf-8")
        wf = other / ".github" / "workflows" / "onrecord.yml"
        wf.parent.mkdir(parents=True)
        wf.write_text("name: mine\n", encoding="utf-8")
        self.assertEqual(run(["init", "."], other)[0], 0)
        self.assertTrue((other / "AGENTS.md").read_text(encoding="utf-8").startswith("# Existing\n"))
        self.assertIn("@AGENTS.md", (other / "CLAUDE.md").read_text(encoding="utf-8"))
        self.assertEqual(wf.read_text(encoding="utf-8"), "name: mine\n")
        self.assertTrue((other / ".onrecord" / "onrecord.py").exists())

    def test_vendored_copy_runs_on_its_own(self):
        self.put("demo", A, WORK.format(id=A))
        res = subprocess.run([sys.executable, str(self.tmp / ".onrecord" / "onrecord.py"), "check"],
                             cwd=str(self.tmp / "record" / "demo"), stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.assertEqual(res.returncode, 0, res.stderr.decode())
        self.assertIn("1 entry checked", res.stdout.decode())

    def test_new_writes_a_skeleton_that_fails_until_filled(self):
        code, out, err = run(["new", "decision", "--topic", "demo", "--title", "[draft] Pick: A", "--by", "Codex/gpt",
                              "--refs", "", "--transcript"], self.tmp)
        self.assertEqual(code, 0, err)
        paths = out.split()
        self.assertEqual(len(paths), 2)
        meta, _, error = onrecord.parse_front_matter((self.tmp / paths[0]).read_text(encoding="utf-8"))
        self.assertIsNone(error)
        self.assertEqual(meta["title"], "[draft] Pick: A")
        self.assertEqual(meta["by"], {"tool": "Codex", "model": "gpt"})
        self.assertEqual(meta["topic_title"], "[draft] Pick: A")
        self.assertIn("E03", self.codes())
        self.assertEqual(run(["new", "work", "--topic", "Bad Topic", "--title", "x", "--by", "a"], self.tmp)[0], 1)
        self.assertEqual(run(["new", "work", "--topic", "demo", "--title", "x"], self.tmp, {"ONRECORD_BY": ""})[0], 1)

    def test_status_shows_what_needs_a_human(self):
        self.put("demo", A, WORK.format(id=A))
        self.put("demo", C, REVIEW.format(id=C, refs=A))
        self.put("demo", D, CHECKPOINT.format(id=D, planned="- Ship it"))
        self.put("demo", E, WORK.format(id=E).replace("topic_title: Demo topic\n", ""))
        self.assertEqual(run(["status"], self.tmp)[0], 0)
        status = (self.tmp / "record" / "STATUS.md").read_text(encoding="utf-8")
        self.assertIn("Review waiting for a decision: [Review of the filter]", status)
        self.assertIn("(2 findings)", status)
        self.assertIn('Not approved: "Ship it"', status)
        self.assertIn("- Ship it **(not approved: no decision cited)**", status)
        self.assertIn("Entries: 4. Topics: 1.", status)
        self.assertIn("### demo - Demo topic", status)
        self.assertIn("Behaviour on the full data set. (`%s`)" % E, status)
        self.assertNotIn("(`%s`)" % A, status)  # before the checkpoint
        index = (self.tmp / "record" / "demo" / "INDEX.md").read_text(encoding="utf-8")
        self.assertIn("refs %s" % A, index)
        # deterministic: a second run changes nothing
        self.assertIn("up to date", run(["status"], self.tmp)[1])
        # a decision on the review clears it
        self.put("demo", "20260131T1300-ffff", DECISION.format(id="20260131T1300-ffff", refs=C))
        self.assertNotIn("Review waiting", run(["status", "--print"], self.tmp)[1])

    def test_report(self):
        self.put("demo", A, WORK.format(id=A))
        self.put("demo", B, DECISION.format(id=B, refs=A))
        self.put("demo", C, REVIEW.format(id=C, refs=A))
        code, out, _ = run(["report", "--topic", "demo"], self.tmp)
        self.assertEqual(code, 0)
        self.assertIn("# AI use statement: demo", out)
        self.assertIn("| Claude Code | test | 2 |", out)
        self.assertIn("Go with A.", out)
        self.assertIn("no decision yet", out)
        self.assertIn("Checker: 0 errors, 0 warnings.", out)
        self.put("demo", B, "Human: not yet\n", suffix=".transcript.md")
        self.assertIn("Use method A **(fails check E04)**", run(["report"], self.tmp)[1])
        self.assertIn("Behaviour on the full data set.", out)
        self.assertEqual(run(["report", "--topic", "nope"], self.tmp)[0], 1)

    def test_commands_need_a_project(self):
        empty = Path(tempfile.mkdtemp(prefix="onrecord-test-"))
        self.addCleanup(shutil.rmtree, str(empty), True)
        code, _, err = run(["check"], empty)
        self.assertEqual(code, 1)
        self.assertIn("onrecord init", err)


@unittest.skipUnless(HAVE_GIT, "git is not installed")
class AppendOnlyTest(Base):
    use_git = True

    def commit(self, message):
        git(self.tmp, "add", "-A")
        git(self.tmp, "commit", "-q", "-m", message)
        out = subprocess.run(["git", "rev-parse", "HEAD"], cwd=str(self.tmp), stdout=subprocess.PIPE, check=True)
        return out.stdout.decode().strip()

    def test_e07_edit_and_delete_are_caught(self):
        path = self.put("demo", A, WORK.format(id=A))
        self.put("demo", B, DECISION.format(id=B, refs=A))
        self.commit("add entries")
        self.assertEqual(self.codes(), [])

        # new, uncommitted and staged files are fine
        self.put("demo", C, REVIEW.format(id=C, refs=A))
        self.assertEqual(self.codes(), [])
        git(self.tmp, "add", "-A")
        self.put("demo", C, REVIEW.format(id=C, refs=A) + "3. [minor] One more.\n")
        self.assertEqual(self.codes(), [])
        self.commit("add review")

        # editing a committed entry is caught before the commit...
        path.write_text(WORK.format(id=A).replace("1 row removed", "0 rows removed"), encoding="utf-8")
        code, data = self.check()
        self.assertEqual(code, 1)
        self.assertEqual([f["code"] for f in data["findings"]], ["E07"])
        self.assertIn("uncommitted", data["findings"][0]["text"])

        # ...and after it, with the commit named
        bad = self.commit("quietly fix the numbers")
        findings = self.check()[1]["findings"]
        self.assertEqual([f["code"] for f in findings], ["E07"])
        self.assertIn(bad[:7], findings[0]["text"])

        # deleting is caught too
        (self.tmp / "record" / "demo" / (B + ".md")).unlink()
        gone = self.commit("drop a decision")
        texts = [f["text"] for f in self.check()[1]["findings"] if f["code"] == "E07"]
        self.assertTrue(any("deleted" in t and gone[:7] in t for t in texts))

        # the human can accept an edit explicitly
        cfg_path = self.tmp / ".onrecord" / "config.json"
        cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
        cfg["allowed_edits"] = [bad, gone[:10]]
        cfg_path.write_text(json.dumps(cfg), encoding="utf-8")
        self.assertNotIn("E07", self.codes())

    def test_generated_files_may_change(self):
        self.put("demo", A, WORK.format(id=A))
        run(["status"], self.tmp)
        self.commit("first")
        self.put("demo", E, WORK.format(id=E).replace("topic_title: Demo topic\n", ""))
        run(["status"], self.tmp)
        self.commit("second")
        self.assertEqual(self.codes(), [])
        status = (self.tmp / "record" / "STATUS.md").read_text(encoding="utf-8")
        self.assertIn("Rules and tool last changed", status)

    def test_unknown_commit_is_a_warning(self):
        text = WORK.format(id=A).replace("topic_title: Demo topic", "commits: [deadbeef1]")
        self.put("demo", A, text)
        self.commit("first")
        self.assertEqual(self.codes(), ["W01"])


class DelegationTest(Base):
    """Agents that work for another agent (subagents, handoffs)."""

    def test_new_refuses_a_delegated_decision(self):
        code, out, err = run(["new", "decision", "--topic", "demo", "--title", "Use B", "--by", "Codex/x",
                              "--delegated-by", "Claude Code"], self.tmp)
        self.assertNotEqual(code, 0)
        self.assertIn("Claude Code", err)
        self.assertFalse((self.tmp / "record" / "demo").exists())

    def test_new_records_who_delegated(self):
        code, out, err = run(["new", "work", "--topic", "demo", "--title", "Do it", "--by", "Codex/x",
                              "--delegated-by", 'agent: "lead" #1'], self.tmp)
        self.assertEqual(code, 0, err)
        meta, _, error = onrecord.parse_front_matter((self.tmp / out.strip()).read_text(encoding="utf-8"))
        self.assertFalse(error)
        self.assertEqual(meta["delegated_by"], "agent: 'lead' #1")

    def test_e10_delegated_decision_is_not_approval(self):
        self.put("demo", A, WORK.format(id=A))
        self.put("demo", B, REVIEW.format(id=B, refs=A))
        self.put("demo", C, DECISION.format(id=C, refs=B).replace("refs:", "delegated_by: Claude Code\nrefs:"))
        self.put("demo", D, CHECKPOINT.format(id=D, planned="- Ship it (%s)" % C))
        self.assertEqual(self.codes(), ["E05", "E10"])
        run(["status"], self.tmp)
        status = (self.tmp / "record" / "STATUS.md").read_text(encoding="utf-8")
        self.assertIn("Review waiting for a decision", status)
        index = (self.tmp / "record" / "demo" / "INDEX.md").read_text(encoding="utf-8")
        self.assertIn("delegated by Claude Code", index)

    def test_empty_values_mean_the_human_asked(self):
        self.put("demo", A, WORK.format(id=A))
        for value in ("null", "none", "[]", ""):
            self.put("demo", C, DECISION.format(id=C, refs=A).replace("refs:", "delegated_by: %s\nrefs:" % value))
            self.assertEqual(self.codes(), [], value)


@unittest.skipUnless(HAVE_GIT, "git is not installed")
class WorktreeTest(Base):
    """Two agents recording at the same time, each in its own worktree."""
    use_git = True

    def commit(self, cwd, message):
        git(cwd, "add", "-A")
        git(cwd, "commit", "-q", "-m", message)

    def test_parallel_worktrees_merge_without_conflicts(self):
        git(self.tmp, "checkout", "-q", "-b", "main")
        self.put("demo", A, WORK.format(id=A))
        run(["status"], self.tmp)
        self.commit(self.tmp, "start")
        side = Path(tempfile.mkdtemp(prefix="onrecord-wt-"))
        self.addCleanup(shutil.rmtree, str(side), True)
        for name, eid in (("a", D), ("b", E)):
            tree = side / name
            git(self.tmp, "worktree", "add", "-q", "-b", name, str(tree))
            path = tree / "record" / "demo" / (eid + ".md")
            path.write_text(WORK.format(id=eid).replace("topic_title: Demo topic\n", ""), encoding="utf-8")
            code, out, err = run(["status"], tree)
            self.assertEqual(code, 0, err)
            self.assertIn("worktree", out)
            self.assertIn(name, out)
            code, out, err = run(["status", "--print"], tree)
            self.assertIn("Entries: 2.", out)
            self.assertEqual(run(["check"], tree)[0], 0)
            self.commit(tree, "entry " + name)
        git(self.tmp, "merge", "-q", "--no-edit", "a")
        git(self.tmp, "merge", "-q", "--no-edit", "b")
        code, out, err = run(["status"], self.tmp)
        self.assertIn("wrote", out)
        self.assertIn("Entries: 3.", (self.tmp / "record" / "STATUS.md").read_text(encoding="utf-8"))
        self.assertEqual(run(["check"], self.tmp)[0], 0)

    def test_force_writes_in_a_worktree(self):
        self.commit(self.tmp, "start")
        side = Path(tempfile.mkdtemp(prefix="onrecord-wt-"))
        self.addCleanup(shutil.rmtree, str(side), True)
        git(self.tmp, "worktree", "add", "-q", "-b", "a", str(side / "a"))
        path = side / "a" / "record" / "demo" / (A + ".md")
        path.parent.mkdir(parents=True)
        path.write_text(WORK.format(id=A), encoding="utf-8")
        code, out, err = run(["status", "--force"], side / "a")
        self.assertIn("wrote", out)


class WorkflowTemplateTest(Base):
    def test_workflow_and_block_have_no_unfilled_placeholders(self):
        wf = (self.tmp / ".github" / "workflows" / "onrecord.yml").read_text(encoding="utf-8")
        self.assertIn("${{ github.ref }}", wf)
        self.assertIn("python3 .onrecord/onrecord.py check", wf)
        self.assertTrue(wf.startswith(onrecord.WORKFLOW_MARK))
        for name in ("AGENTS.md", ".onrecord/FORMAT.md"):
            text = (self.tmp / name).read_text(encoding="utf-8")
            self.assertNotRegex(text, r"\{(records|cmd|quote|verified|unverified|planned|mark)\}")
        self.assertLess(len((self.tmp / "AGENTS.md").read_text(encoding="utf-8")), 4000)


if __name__ == "__main__":
    unittest.main()
