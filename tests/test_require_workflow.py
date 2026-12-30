import json
import os
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

HOOK = Path(__file__).resolve().parents[1] / "adapters" / "claude" / "hooks" / "require-workflow.py"

SOURCE_EDIT = ("Edit", {"file_path": "/repo/src/jobs.py"})
TEST_EDIT = ("Write", {"file_path": "/repo/tests/test_jobs.py"})
TRAINING_EDIT = ("Edit", {"file_path": "/work/sedd-loss-sync/pkg/optim/muon.py"})
RULE_EDIT = ("Edit", {"file_path": "/home/u/agent-config/shared/skills/audit/shared.md"})
COMMIT = ("Bash", {"command": "cd /repo && git -C . commit -m x"})


def skill_load(name):
    message = {"content": [{"type": "tool_use", "name": "Skill", "input": {"skill": name}}]}
    return json.dumps({"type": "assistant", "message": message}, separators=(",", ":")) + "\n"


COMPACTION = json.dumps({"type": "system", "subtype": "compact_boundary"}, separators=(",", ":")) + "\n"


class RequireWorkflowTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.state = Path(tmp.name) / "state"
        self.transcript = Path(tmp.name) / "transcript.jsonl"
        self.transcript.write_text('{"type":"user","message":{"content":"build that"}}\n')

    def denied_workflows(self, call, session="s1", **event):
        tool, tool_input = call
        payload = {
            "session_id": session,
            "transcript_path": str(self.transcript),
            "tool_name": tool,
            "tool_input": tool_input,
            **event,
        }
        out = subprocess.run(
            ["python3", "-I", str(HOOK)],
            input=json.dumps(payload),
            capture_output=True,
            text=True,
            check=True,
            env={**os.environ, "S22CHAN_WORKFLOW_GATE_STATE": str(self.state)},
        ).stdout
        if not out:
            return []
        decision = json.loads(out)["hookSpecificOutput"]
        self.assertEqual(decision["permissionDecision"], "deny")
        return re.findall(r"`([^`]+)`", decision["permissionDecisionReason"])

    def test_denies_naming_the_workflow_that_covers_the_call(self):
        for number, (call, workflows) in enumerate((
            (SOURCE_EDIT, ["design-python-code"]),
            (TEST_EDIT, ["verify-behavioral-tests"]),
            (COMMIT, ["polish-commits"]),
            (RULE_EDIT, ["maintain-agent-instructions"]),
            (("Write", {"file_path": "/repo/pkg/CLAUDE.md"}), ["maintain-agent-instructions"]),
            (TRAINING_EDIT, ["design-python-code", "verify-ml-training-changes"]),
            (
                ("Edit", {"file_path": "/repo/models/trainer_test.py"}),
                ["verify-behavioral-tests", "verify-ml-training-changes"],
            ),
        )):
            with self.subTest(call=call):
                self.assertEqual(self.denied_workflows(call, session=f"s{number}"), workflows)

    def test_allows_the_call_once_its_workflow_is_loaded(self):
        for call, workflow in (
            (SOURCE_EDIT, "design-python-code"),
            (TEST_EDIT, "verify-behavioral-tests"),
            (COMMIT, "polish-commits"),
        ):
            with self.subTest(workflow=workflow):
                with self.transcript.open("a") as transcript:
                    transcript.write(skill_load(workflow))
                self.assertEqual([], self.denied_workflows(call))

    def test_allows_a_commit_after_the_user_typed_the_command(self):
        with self.transcript.open("a") as transcript:
            transcript.write(json.dumps({"content": "<command-name>/polish-commits</command-name>"}) + "\n")
        self.assertEqual([], self.denied_workflows(COMMIT))

    def test_another_workflow_does_not_satisfy_the_call(self):
        with self.transcript.open("a") as transcript:
            transcript.write(skill_load("polish-commits"))
        self.assertEqual(self.denied_workflows(SOURCE_EDIT), ["design-python-code"])

    def test_denies_once_per_session_and_workflow(self):
        self.assertEqual(self.denied_workflows(SOURCE_EDIT), ["design-python-code"])
        self.assertEqual([], self.denied_workflows(SOURCE_EDIT))
        self.assertEqual(self.denied_workflows(COMMIT), ["polish-commits"])
        self.assertEqual(self.denied_workflows(SOURCE_EDIT, session="s2"), ["design-python-code"])

    def test_compaction_requires_loading_the_workflow_again(self):
        self.assertEqual(self.denied_workflows(COMMIT), ["polish-commits"])
        with self.transcript.open("a") as transcript:
            transcript.write(skill_load("polish-commits") + COMPACTION)
        self.assertEqual(self.denied_workflows(COMMIT), ["polish-commits"])
        self.assertEqual([], self.denied_workflows(COMMIT))
        with self.transcript.open("a") as transcript:
            transcript.write(COMPACTION + skill_load("polish-commits"))
        self.assertEqual([], self.denied_workflows(COMMIT))

    def test_names_only_the_workflows_still_missing(self):
        with self.transcript.open("a") as transcript:
            transcript.write(skill_load("design-python-code"))
        self.assertEqual(self.denied_workflows(TRAINING_EDIT), ["verify-ml-training-changes"])

    def test_a_training_word_above_the_files_directory_does_not_count(self):
        call = ("Edit", {"file_path": "/work/sedd-loss-sync/pkg/data/pretrained.py"})
        self.assertEqual(self.denied_workflows(call), ["design-python-code"])

    def test_allows_calls_no_workflow_covers(self):
        for call in (
            ("Edit", {"file_path": "/repo/README.md"}),
            ("Write", {"file_path": "/tmp/probe/check.py"}),
            ("Write", {"file_path": "/tmp/probe/CLAUDE.md"}),
            ("Edit", {"file_path": "/home/u/agent-config/scenarios/gate.md"}),
            ("Bash", {"command": "git log --grep commit"}),
            ("Bash", {"command": "git show HEAD"}),
        ):
            with self.subTest(call=call):
                self.assertEqual([], self.denied_workflows(call))

    def test_allows_a_subagent(self):
        self.assertEqual([], self.denied_workflows(SOURCE_EDIT, agent_id="a1"))


if __name__ == "__main__":
    unittest.main()
