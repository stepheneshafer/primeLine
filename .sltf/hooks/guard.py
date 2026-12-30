"""PreToolUse guard hook for SLTF nodes (Claude Code).

The orchestrator sets these environment variables for each node:
- SLTF_WORKTREE: the task worktree. A node reads and writes only inside it.
- SLTF_NODE: the node name.
- SLTF_READONLY: "1" for a node that must not change files (tester, verifier, reviewer, approver, ...).
- SLTF_OWNED: the globs of the only files that the node can write, separated by "|" (a lane, the tester).
- SLTF_LOCKED: the globs of files that the node cannot write, separated by "|" (the red tests, for the writer).
- SLTF_GUARD_LOG: a file that gets 1 line for each denied call.
- SLTF_SCRATCH: a temp folder outside the repository. Each node can read and write there (sample data).
- SLTF_RUNNERS: the command prefixes of the project policy (`bash_runners_extra`), separated by "|". A single
  command that starts with one of them skips the deny list of commands. The path and git rules still apply.

Rules:
- Read, Grep, Glob: the path is inside the worktree.
- Edit, Write, NotebookEdit: the path is inside the worktree, not in `.git/` or `.sltf/`, one of the owned
  files (if the node has owned files), and not a locked file. A read-only node cannot write.
- Bash: no background run (a node waits for each test run), no git write command, no install,
  no network tool, no path outside the worktree, and no redirect to a file that the node cannot write.
  A runner of the project policy skips the deny list (for example the suite command through `wsl.exe -e`).
The hook prints a deny decision as JSON. With no SLTF_WORKTREE it allows each call (not an SLTF node).
"""
from __future__ import annotations

import datetime
import json
import os
import re
import sys

GIT_READ = {"status", "diff", "log", "show", "blame", "ls-files", "rev-parse", "grep", "cat-file", "describe",
            "shortlog", "ls-tree"}
DENY_BASH = [
    (re.compile(r"\b(pip3?|python\S*\s+-m\s+pip)\s+(install|uninstall|download)\b"), "no install"),
    (re.compile(r"\buv\s+(add|pip|sync|tool|run|venv|lock|remove)\b"), "no install"),
    (re.compile(r"\b(npm|pnpm|yarn|bun)\s+(i|install|add|ci|create|dlx)\b|\bnpx\b|\bbunx\b"), "no install"),
    (re.compile(r"\b(curl|wget|ssh|scp|sftp|ftp|nc|ncat|telnet)\b|Invoke-WebRequest|Invoke-RestMethod|\biwr\b"),
     "no network tool"),
    (re.compile(r"\bgh\s"), "no GitHub command"),
    (re.compile(r"\bwsl(?:\.exe\b|\b(?!\.exe))(?!\s+-e\s+python3\s+-B\s+-m\s+(unittest|pytest)\b)"),
     "WSL runs only `wsl.exe -e python3 -B -m unittest` or `-m pytest`"),
    (re.compile(r"\b(claude|codex|opencode)\s"), "no nested agent"),
    (re.compile(r"\b(sudo|runas|shutdown|reg\s+add|setx|schtasks)\b"), "no system command"),
    (re.compile(r"\brm\s+(-\w*\s+)*(/|~|\$HOME|\*)(\s|$)"), "no delete outside the worktree"),
]
ABS_PATH = re.compile(r"""(?<![\w.$-])((?:[A-Za-z]:[\\/]|/[A-Za-z]/|/(?:tmp|home|usr|etc|var|mnt|Users|root|opt|srv)\b|~[\\/]|\$HOME|\$USERPROFILE|%\w+%)[^\s"'`;|&<>)]*)""")


def norm(path: str) -> str:
    path = path.strip().strip("\"'")
    m = re.match(r"^/([A-Za-z])/(.*)$", path)            # Git Bash form /c/Users/...
    if m:
        path = f"{m.group(1)}:/{m.group(2)}"
    if path.startswith("/tmp"):
        path = os.environ.get("TEMP", "/tmp") + path[4:]
    path = os.path.expanduser(os.path.expandvars(path))
    return os.path.normcase(os.path.realpath(os.path.abspath(path))).replace("\\", "/")


def inside(path: str, root: str) -> bool:
    path, root = norm(path), norm(root)
    return path == root or path.startswith(root.rstrip("/") + "/")


def rel(path: str, root: str) -> str:
    return norm(path)[len(norm(root).rstrip("/")) + 1:]


def glob_match(glob: str, path: str) -> bool:
    rx = re.escape(glob.replace("\\", "/")).replace(r"\*\*/", "(?:.*/)?").replace(r"\*\*", ".*").replace(r"\*", "[^/]*")
    return re.match("^" + rx + "$", path, re.IGNORECASE) is not None


def check(tool: str, args: dict, cwd: str, env: dict) -> str | None:
    """Return the reason of a deny, or None to allow."""
    root = env.get("SLTF_WORKTREE")
    if not root:
        return None
    readonly = env.get("SLTF_READONLY") == "1"
    owned = [g for g in env.get("SLTF_OWNED", "").split("|") if g]
    locked = [g for g in env.get("SLTF_LOCKED", "").split("|") if g]
    scratch = env.get("SLTF_SCRATCH") or ""

    def allowed(p: str) -> bool:
        return inside(p, root) or bool(scratch and inside(p, scratch))

    def resolve(p: str) -> str:
        return p if os.path.isabs(p) or re.match(r"^(/[A-Za-z]/|~)", p) else os.path.join(cwd or root, p)

    def owner_fault(r: str) -> str | None:
        if owned and not any(glob_match(g, r) for g in owned):
            return f"this node does not own {r}. Owned files: {', '.join(owned)}. Name the needed change in your report"
        if any(glob_match(g, r) for g in locked):
            return f"{r} is a red test of the tester. Do not change it. If the test is wrong, say so in `test_fault`"
        return None

    if tool in ("Read", "Grep", "Glob"):
        target = args.get("file_path") or args.get("path")
        if target and not allowed(resolve(target)):
            return f"{tool} outside the task worktree: {target}"
        pattern = args.get("pattern", "") if tool == "Glob" else ""
        if pattern and (os.path.isabs(pattern) or pattern.startswith("..") or "/../" in pattern):
            return f"Glob outside the task worktree: {pattern}"
        return None

    if tool in ("Edit", "Write", "NotebookEdit", "MultiEdit"):
        target = args.get("file_path") or args.get("notebook_path") or ""
        if target and scratch and inside(resolve(target), scratch):
            return None
        if readonly:
            return f"{env.get('SLTF_NODE', 'this node')} is read-only and cannot write files"
        if not target or not inside(resolve(target), root):
            return f"write outside the task worktree: {target}"
        r = rel(resolve(target), root)
        if r.startswith(".git/") or r == ".git":
            return "write into .git"
        if r.startswith(".sltf/"):
            return "the task folder and the SLTF files belong to the orchestrator. Put your report in your final answer"
        return owner_fault(r)

    if tool in ("Bash", "PowerShell"):
        cmd = args.get("command", "")
        if args.get("run_in_background"):
            return "no background run. Run the command in the foreground and wait for its result"
        if tool == "PowerShell":
            return "use the Bash tool"
        for m in re.finditer(r"\bgit\s+(?:-C\s+\S+\s+|-c\s+\S+\s+|--no-pager\s+)*([a-z][a-z-]*)", cmd):
            if m.group(1) not in GIT_READ:
                return f"git {m.group(1)} is not allowed. The orchestrator makes each commit. No agent merges"
        runners = [r for r in env.get("SLTF_RUNNERS", "").split("|") if r]
        runner = any(cmd.strip() == r or cmd.strip().startswith(r + " ") for r in runners) \
            and not re.search(r"[;&|`\n]|\$\(", cmd)
        for rx, why in [] if runner else DENY_BASH:
            if rx.search(cmd):
                return f"{why}: {rx.search(cmd).group(0).strip()}"
        if any(float(s) > 30 for s in re.findall(r"\bsleep\s+(\d+(?:\.\d+)?)\b", cmd)):
            return "no sleep over 30 s. Lanes land together after the last lane ends, so a node never waits for another node"
        if re.search(r"(^|[\s;&|(])cd\s+\.\.", cmd) or "../.." in cmd:
            return "no path above the task worktree"
        for m in ABS_PATH.finditer(cmd):
            p = m.group(1)
            if p.startswith("%") or "$" in p:
                return f"no environment path in a command: {p}"
            if not allowed(p):
                return f"path outside the task worktree: {p}. Use the scratch folder of the prompt for temp files"
        if scratch and any(inside(m.group(1), scratch) for m in ABS_PATH.finditer(cmd)):
            return None                       # a command on the scratch folder. The orchestrator checks the repository after the node
        if readonly and re.search(r"(^|[\s;&|])(rm|mv|cp|del|rmdir|touch|tee|sed\s+-i|truncate)\s", cmd):
            return f"{env.get('SLTF_NODE', 'this node')} is read-only: no file change command"
        plain = re.sub(r"\"[^\"]*\"|'[^']*'", "", re.sub(r"\d?>{1,2}\s*/dev/null|\d?>&\d", "", cmd))
        if readonly and re.search(r">{1,2}", plain):
            return f"{env.get('SLTF_NODE', 'this node')} is read-only: no output redirect to a file"
        # A redirect or `tee` to a file that the node does not own. The orchestrator checks the worktree for the rest.
        for m in re.finditer(r"(?:>{1,2}|\btee\s+(?:-a\s+)?)\s*([^\s;|&)]+)", plain):
            fault = owner_fault(rel(resolve(m.group(1)), root)) if inside(resolve(m.group(1)), root) else None
            if fault:
                return fault
        return None

    if tool in ("WebFetch", "WebSearch", "Agent", "Task"):
        return f"{tool} is not available to SLTF nodes"
    return None


def main() -> int:
    try:
        data = json.load(sys.stdin)
    except Exception:
        data = {}
    tool = data.get("tool_name", "")
    reason = check(tool, data.get("tool_input") or {}, data.get("cwd") or os.getcwd(), os.environ)
    if reason is None:
        return 0
    log = os.environ.get("SLTF_GUARD_LOG")
    if log:
        try:
            with open(log, "a", encoding="utf-8") as fh:
                stamp = datetime.datetime.now().isoformat(timespec="seconds")
                fh.write(json.dumps({"time": stamp, "node": os.environ.get("SLTF_NODE"), "tool": tool,
                                     "reason": reason, "input": data.get("tool_input")}) + "\n")
        except OSError:
            pass
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                                             "permissionDecisionReason": "SLTF guard: " + reason}}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
