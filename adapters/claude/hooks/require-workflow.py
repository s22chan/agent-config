#!/usr/bin/env python3
"""PreToolUse hook: deny an edit or a commit once when a workflow that covers it is not loaded.

Covered calls: an edit to a Python file, to an agent instruction file, or to
training code, and a commit.

Reads the hook input on stdin. Set S22CHAN_WORKFLOW_GATE_STATE to change where
the one-denial markers are kept.
"""

import json
import os
import re
import sys
from pathlib import Path

SCRATCH = re.compile(r"^(/tmp/|/var/tmp/|.*/tmp/|.*/\.vast_trash/)")
TEST_PATH = re.compile(r"(^|/)(tests?/|test_[^/]*\.py$|[^/]*_test\.py$|conftest\.py$)")
INSTRUCTION_PATH = re.compile(
    r"(^|/)(AGENTS|CLAUDE|SKILL)\.md$"
    r"|/\.claude/(rules|skills|agents|commands)/"
    r"|/agent-config/(instructions|shared|adapters|preferences)/"
)
# Matched against the file name and its directory only, so a worktree named
# after a training topic does not make every file in it training code.
TRAINING_WORD = re.compile(
    r"(?<![a-z])(train(er|ing)?s?|optim(izer)?s?|loss(es)?|checkpoint(s|ing)?|ckpt|grad(ient)?s?|ddp|samplers?|callbacks?)(?![a-z])"
)
COMMIT = re.compile(r"(^|[;&|(]\s*)git( +-\S+( +[^-;&| ]\S*)?)* +commit(\s|$)")


def needed_workflows(tool, tool_input):
    if tool == "Bash":
        return ["polish-commits"] if COMMIT.search(tool_input.get("command", "")) else []
    if tool not in ("Edit", "Write"):
        return []
    path = tool_input.get("file_path", "")
    if SCRATCH.match(path):
        return []
    needed = []
    if INSTRUCTION_PATH.search(path):
        needed.append("maintain-agent-instructions")
    if path.endswith(".py"):
        needed.append("verify-behavioral-tests" if TEST_PATH.search(path) else "design-python-code")
        if TRAINING_WORD.search("/".join(path.lower().split("/")[-2:])):
            needed.append("verify-ml-training-changes")
    return needed


def loaded(transcript, workflow):
    name = re.escape(workflow)
    return bool(re.search(rf'\\?"skill\\?"\s*:\s*\\?"{name}\\?"|<command-name>/?{name}<', transcript))


def main():
    event = json.load(sys.stdin)
    # A subagent does not share the main session's loaded workflows or its transcript.
    if event.get("agent_id") or event.get("agent_type"):
        return
    needed = needed_workflows(event.get("tool_name"), event.get("tool_input") or {})
    if not needed:
        return
    try:
        transcript = Path(event.get("transcript_path", "")).read_text(errors="replace")
    except OSError:
        # Without a transcript the hook cannot tell, so it does not block.
        return
    state = Path(os.environ.get("S22CHAN_WORKFLOW_GATE_STATE", Path.home() / ".claude" / "workflow-gate"))
    session = event.get("session_id", "unknown")
    # Deny once per session and workflow: a session that cannot load the
    # workflow is delayed by one call, not stopped.
    missing = [
        workflow
        for workflow in needed
        if not loaded(transcript, workflow) and not (state / f"{session}.{workflow}").exists()
    ]
    if not missing:
        return
    state.mkdir(parents=True, exist_ok=True)
    for workflow in missing:
        (state / f"{session}.{workflow}").touch()
    names = ", ".join(f"`{workflow}`" for workflow in missing)
    reason = f"Not loaded in this session: {names}. Load each with the Skill tool, apply it, then retry this call."
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": reason}}))


main()
