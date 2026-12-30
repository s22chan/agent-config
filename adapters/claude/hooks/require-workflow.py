#!/usr/bin/env python3
"""PreToolUse hook: deny an edit or a commit once when a workflow that covers it is not loaded.

Covered calls: an edit to a Python file, to an agent instruction file, or to
training code, and a commit. Compaction removes a loaded workflow's rules from
the conversation, so only a load since the last compaction counts.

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
COMPACTION = re.compile(r'"subtype"\s*:\s*"compact_boundary"')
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
    *compacted, current = COMPACTION.split(transcript)
    state = Path(os.environ.get("S22CHAN_WORKFLOW_GATE_STATE", Path.home() / ".claude" / "workflow-gate"))
    session = event.get("session_id", "unknown")
    # Deny once per workflow until the next compaction: a session that cannot
    # load the workflow is delayed by one call, not stopped.
    denials = {workflow: state / f"{session}.{len(compacted)}.{workflow}" for workflow in needed}
    missing = [
        workflow for workflow in needed if not loaded(current, workflow) and not denials[workflow].exists()
    ]
    if not missing:
        return
    state.mkdir(parents=True, exist_ok=True)
    for workflow in missing:
        denials[workflow].touch()
    names = ", ".join(f"`{workflow}`" for workflow in missing)
    reason = (
        f"Not loaded since this conversation started or was last compacted: {names}. "
        "Load each with the Skill tool, apply it to this call, then retry."
    )
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": reason}}))


main()
