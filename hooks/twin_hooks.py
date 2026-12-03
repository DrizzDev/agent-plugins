"""The plugin's hooks: what it does on its own, without a command typed.

    session       at the start of a session: when the twin CLI is missing, or
                  older than this plugin, the agent is told in one line and
                  /twin:setup fixes it; when either is older than the newest
                  release, the line says which and how to update it;
                  otherwise nothing is said
    after-shell   after a shell command that ran `twin world run <folder>`:
                  the agent is told what the run did in the world -- how many
                  calls, which changed something, which failed -- read from
                  `twin world calls <folder> --json`

One script for every agent that reads the plugin's hooks/hooks.json, each with
its own input and output (2026-11, from each one's hook reference):

    Claude Code, Codex, Gemini CLI  {"hookSpecificOutput": {"hookEventName", "additionalContext"}}
    GitHub Copilot CLI              {"additionalContext"} at the top level; camelCase input
                                    (toolName, toolArgs) for its own event names

It says only facts (counts, tool names), never a token or a message's text --
what a twin holds is test data, and text from it is not for the agent's
context -- and stays quiet on anything it cannot read: a hook that fails or
prints noise lands in every session. Quiet by design, as the published
plugins that do this learned (Vercel's turned its context off by default after
complaints; Stripe's and Anthropic's own fail open):

    TWIN_PLUGIN_HOOKS=off   no hook says anything (Claude Code cannot turn off
                            one plugin's hooks alone)
    CI=true                 the same: a pipeline has no one to tell
    once                    the session note is said once per state (missing,
                            or this version older than that one), kept in the
                            plugin's data folder; said again when it changes
    TWIN_NO_UPDATE_NOTIFIER no newest-release check (the CLI's own switch);
                            the check asks GitHub at most once a day, for 3 s
                            at most, and reads the day's answer the CLI kept

Standard library only, run with `python3 -I`.
"""

import json
import os
import pathlib
import re
import shlex
import shutil
import subprocess
import sys
import time
from typing import Any, Dict, List, Optional, Sequence

HERE = pathlib.Path(__file__).resolve().parent
# where the CLI's own update check looks (core/update.py): DrizzDev/releases
# is drizz's first, so the list is read and filtered by our tag
RELEASES_URL = "https://api.github.com/repos/DrizzDev/releases/releases?per_page=100"
TAG = "twin-harness-v"
DAY = 24 * 3600
SHOWN = 5  # writes and failures named, at most
OFF = ("off", "0", "no", "false", "none")


def silenced() -> bool:
    """TWIN_PLUGIN_HOOKS=off, or a CI run: say nothing."""
    if os.environ.get("TWIN_PLUGIN_HOOKS", "").strip().lower() in OFF:
        return True
    return os.environ.get("CI", "").strip().lower() in ("1", "true", "yes")


def _seen_file() -> Optional[pathlib.Path]:
    """Where the last session note said is kept: the plugin's data folder."""
    for var in ("CLAUDE_PLUGIN_DATA", "PLUGIN_DATA", "COPILOT_PLUGIN_DATA"):
        folder = os.environ.get(var)
        if folder:
            return pathlib.Path(folder) / "session-note"
    return None


def once(note: Optional[str], key: str) -> Optional[str]:
    """The note, unless the same state was already said; None clears the record."""
    seen = _seen_file()
    if seen is None:
        return note
    try:
        if note is None:
            seen.unlink(missing_ok=True)
            return None
        if seen.is_file() and seen.read_text() == key:
            return None
        seen.parent.mkdir(parents=True, exist_ok=True)
        seen.write_text(key)
    except OSError:
        pass
    return note


def plugin_version() -> Optional[str]:
    """This plugin's version, from the manifest the build wrote beside it."""
    for manifest in (".claude-plugin/plugin.json", ".cursor-plugin/plugin.json", "gemini-extension.json"):
        try:
            return str(json.loads((HERE.parent / manifest).read_text())["version"])
        except (OSError, ValueError, KeyError, TypeError):
            continue
    return None


def _numbers(version: str) -> List[int]:
    return [int(n) for n in re.findall(r"\d+", version)[:3]]


def _state_file() -> pathlib.Path:
    """The CLI's state file (core/update.py), where it keeps the newest release it saw."""
    base = os.environ.get("XDG_CONFIG_HOME") or str(pathlib.Path.home() / ".config")
    return pathlib.Path(base) / "twin" / "state.json"


def _cache_file() -> Optional[pathlib.Path]:
    seen = _seen_file()
    return seen.with_name("latest-release") if seen else None


def _fresh(path: Optional[pathlib.Path]) -> Optional[str]:
    """The newest version a file kept, if it was asked within the day."""
    if path is None:
        return None
    try:
        got = json.loads(path.read_text())
        if time.time() - float(got.get("checked_at", 0)) < DAY:
            latest = got.get("latest")
            version = latest.get("version") if isinstance(latest, dict) else None
            return str(version) if version else None
    except (OSError, ValueError, TypeError, AttributeError):
        pass
    return None


def newest_release() -> Optional[str]:
    """The newest published twin release: the day's answer the CLI or this hook
    kept, else asked of GitHub once (3 s at most) and kept. None on any error,
    and with TWIN_NO_UPDATE_NOTIFIER set."""
    if os.environ.get("TWIN_NO_UPDATE_NOTIFIER"):
        return None
    cache = _cache_file()
    known = _fresh(_state_file()) or _fresh(cache)
    if known:
        return known
    import urllib.request

    url = os.environ.get("TWIN_RELEASES_URL") or RELEASES_URL
    req = urllib.request.Request(
        url, headers={"Accept": "application/vnd.github+json", "User-Agent": "twin-plugin-update-check"}
    )
    try:
        with urllib.request.urlopen(req, timeout=3) as r:
            releases = json.loads(r.read())
    except Exception:  # noqa: BLE001 -- no network, a rate limit: nothing is said
        return None
    best: Optional[List[int]] = None
    for rel in releases if isinstance(releases, list) else []:
        tag = str(rel.get("tag_name") or "") if isinstance(rel, dict) else ""
        if not tag.startswith(TAG) or rel.get("draft") or rel.get("prerelease"):
            continue
        v = _numbers(tag[len(TAG) :])
        if len(v) == 3 and (best is None or v > best):
            best = v
    if best is None:
        return None
    version = ".".join(map(str, best))
    if cache is not None:
        try:
            cache.parent.mkdir(parents=True, exist_ok=True)
            cache.write_text(json.dumps({"checked_at": time.time(), "latest": {"version": version}}))
        except OSError:
            pass
    return version


def twin() -> Optional[str]:
    """The twin CLI: on PATH, or where the install script puts it."""
    found = shutil.which("twin")
    if found:
        return found
    local = pathlib.Path.home() / ".local" / "bin" / "twin"
    return str(local) if local.is_file() and os.access(local, os.X_OK) else None


def cli_version(path: str) -> Optional[str]:
    """The version `twin --version` prints, or None."""
    try:
        out = subprocess.run([path, "--version"], capture_output=True, text=True, timeout=10).stdout
    except (OSError, subprocess.SubprocessError):
        return None
    match = re.search(r"twin (\d+\.\d+\.\d+)", out)
    return match.group(1) if match else None


def session_note() -> Optional[str]:
    """What the agent is told at session start, or None when all is well."""
    path = twin()
    if path is None:
        return once(
            "Drizz Twins: the twin CLI is not installed on this machine. The user can type /twin:setup "
            "($twin:setup in Codex), which installs it after asking, signs in and makes a first world.",
            "missing",
        )
    have, want = cli_version(path), plugin_version()
    if have and want and _numbers(have) < _numbers(want):
        return once(
            f"Drizz Twins: the twin CLI here is {have}, older than this plugin ({want}); some plugin steps "
            "need the newer one. The user can type /twin:setup ($twin:setup in Codex), which upgrades it after asking.",
            f"old {have} {want}",
        )
    latest = newest_release() if have or want else None
    if latest:
        # either one behind the newest release is said, with how to update it:
        # the CLI's own notice shows only in a terminal, never to an agent
        # running it, and nothing else says the plugin is old
        cli_old = bool(have) and _numbers(latest) > _numbers(have)
        plugin_old = bool(want) and _numbers(latest) > _numbers(want)
        steps = []
        if cli_old:
            steps.append(f"the CLI here is {have}: /twin:setup ($twin:setup in Codex) upgrades it after asking")
        if plugin_old:
            steps.append(
                f"this plugin is {want}: it updates from the agent's plugin manager (Claude Code: "
                "`claude plugin marketplace update drizz`, then `claude plugin update twin@drizz`; "
                "Codex: `codex plugin marketplace upgrade drizz`)"
            )
        if steps:
            return once(
                f"Drizz Twins: twin {latest} is out. The user can update: " + "; ".join(steps) + ".",
                f"behind {have} {want} {latest}",
            )
    return once(None, "")


def command_of(payload: Dict[str, Any]) -> str:
    """The shell command a tool ran, from each agent's own field."""
    for key in ("tool_input", "toolArgs"):
        value = payload.get(key)
        if isinstance(value, dict) and isinstance(value.get("command"), str):
            return value["command"]
        if isinstance(value, str):
            try:
                parsed = json.loads(value)
            except ValueError:
                return value
            if isinstance(parsed, dict) and isinstance(parsed.get("command"), str):
                return parsed["command"]
    return ""


_HEREDOC = re.compile(r"<<-?\s*['\"]?(\w+)['\"]?[^\n]*\n.*?\n\s*\1\s*(?:\n|$)", re.S)
# words that run the command after them, with the options each takes a value for
_WRAPPERS = {
    "env": (),
    "time": (),
    "nohup": (),
    "command": (),
    "exec": (),
    "sudo": ("-u", "-g"),
    "nice": ("-n",),
    "timeout": ("-s", "-k"),
    "stdbuf": (),
}
_KEYWORDS = {"if", "then", "else", "elif", "do", "while", "until", "{", "!"}


def _commands(command: str) -> List["tuple[List[str], bool]"]:
    """Each simple command in a shell line, as (words, sent to the background):
    split on ; && || | & ( ) and newlines by a shell-aware lexer (a quoted `;`
    in a prompt is not a split, a `#` inside a word is not a comment), heredoc
    bodies left out, `bash -c '...'` and Codex's `zsh -lc "..."` looked into."""
    command = _HEREDOC.sub("\n", command).replace("\\\n", " ").replace("\n", " ; ")
    lexer = shlex.shlex(command, posix=True, punctuation_chars=";&|()")
    lexer.commenters = ""  # a shell starts a comment only at a word's start: handled below
    lexer.whitespace_split = True
    found: List["tuple[List[str], bool]"] = []
    words: List[str] = []
    commented = False
    try:
        for token in lexer:
            if token and set(token) <= set(";&|()"):
                if not commented:
                    found.append((words, token == "&"))
                words, commented = [], commented and token not in (";",)
                continue
            if commented:
                continue
            if token.startswith("#"):  # a comment, to the end of the line: the command ends here
                found.append((words, False))
                words, commented = [], True
                continue
            words.append(token)
    except ValueError:  # an unclosed quote: what was read so far
        pass
    if words:
        found.append((words, False))
    out: List["tuple[List[str], bool]"] = []
    for words, background in found:
        shell = bool(words) and pathlib.PurePath(words[0]).name in ("bash", "sh", "zsh", "dash")
        flag = next((i for i, w in enumerate(words[1:], 1) if re.fullmatch(r"-[a-z]*c[a-z]*", w)), None)
        if shell and flag is not None and flag + 1 < len(words):
            out.extend((inner, inner_bg or background) for inner, inner_bg in _commands(words[flag + 1]))
        elif words:
            out.append((words, background))
    return out


def _command_word(words: List[str]) -> List[str]:
    """The command itself: past VAR=value, keywords and wrappers (with their options)."""
    while words:
        head = words[0]
        if re.match(r"^[A-Za-z_][A-Za-z0-9_]*=", head) or head in _KEYWORDS:
            words = words[1:]
        elif pathlib.PurePath(head).name in _WRAPPERS:
            takes = _WRAPPERS[pathlib.PurePath(head).name]
            words = words[1:]
            while words and (words[0].startswith("-") or re.match(r"^[A-Za-z_][A-Za-z0-9_]*=", words[0])):
                words = words[2:] if words[0] in takes else words[1:]
            if pathlib.PurePath(head).name == "timeout" and words and re.fullmatch(r"[\d.]+[smhd]?", words[0]):
                words = words[1:]  # its duration
        elif head in ("uv", "uvx") and "twin" in words:  # uv run twin ..., uvx twin ...
            words = words[words.index("twin") :]
        else:
            break
    return words


def run_folders(command: str, include_background: bool = True) -> List[str]:
    """The world folder of each `twin world run <folder>` in a shell command."""
    folders: List[str] = []
    for words, background in _commands(command):
        if background and not include_background:
            continue
        words = _command_word(words)
        if not words or pathlib.PurePath(words[0]).name != "twin":
            continue
        rest = [w for w in words[1:] if w not in ("--json", "--agent")]
        if rest[:2] != ["world", "run"]:
            continue
        for arg in rest[2:]:
            if arg == "--":
                break
            if not arg.startswith("-"):
                folders.append(arg)
                break
    return folders


def calls_of(folder: str, cwd: str, timeout: float = 25) -> Optional[List[Dict[str, Any]]]:
    """The world's calls, from `twin world calls <folder> --json`; None when it cannot be read."""
    path = twin()
    if path is None:
        return None
    try:
        done = subprocess.run(
            [path, "world", "calls", folder, "--json"],
            capture_output=True,
            text=True,
            timeout=max(timeout, 1),
            cwd=cwd or None,
        )
        calls = json.loads(done.stdout) if done.returncode == 0 else None
    except (OSError, subprocess.SubprocessError, ValueError):
        return None
    return calls if isinstance(calls, list) else None


def _named(calls: Sequence[Dict[str, Any]]) -> str:
    names = [f"{c.get('app', '?')} {c.get('tool', '?')}" for c in calls[:SHOWN]]
    return ", ".join(names) + (f" and {len(calls) - SHOWN} more" if len(calls) > SHOWN else "")


def summary(folder: str, calls: Sequence[Dict[str, Any]]) -> str:
    """One sentence on a world's calls: how many, which changed something, which failed."""
    writes = [c for c in calls if c.get("changes")]
    failed = [c for c in calls if str(c.get("status", "OK")).upper() != "OK"]
    text = f"Drizz Twins: in world `{folder}`, {len(calls)} call{'s' if len(calls) != 1 else ''} so far"
    if not calls:
        return (
            f"Drizz Twins: in world `{folder}`, no call reached the twin. The agent may be pointed at the real "
            "service instead, or not connected to the world; /twin:doctor finds out which."
        )
    text += f"; {len(writes)} changed something" + (f" ({_named(writes)})" if writes else "")
    text += f"; {len(failed)} failed" + (f" ({_named(failed)})" if failed else "")
    return text + f". `twin world calls {shlex.quote(folder)}` lists every call."


def _backgrounded(payload: Dict[str, Any]) -> bool:
    """A Bash call the agent sent to the background: its run has only just started."""
    tool_input = payload.get("tool_input")
    return isinstance(tool_input, dict) and bool(tool_input.get("run_in_background"))


def after_shell_note(payload: Dict[str, Any]) -> Optional[str]:
    """What the agent is told after a shell command, or None when it ran no world."""
    import time

    # a run sent to the background (`&`, or the tool's own option) has only just
    # started: its calls are not in yet, and "no call reached the twin" would be false
    folders = [] if _backgrounded(payload) else run_folders(command_of(payload), include_background=False)
    if not folders:
        return None
    cwd = str(payload.get("cwd") or "")
    notes = []
    deadline = time.monotonic() + 25  # all the folders together, inside the hook's 30 s
    for folder in dict.fromkeys(folders):
        left = deadline - time.monotonic()
        if left < 2:
            break
        calls = calls_of(folder, cwd, left)
        if calls is not None:
            notes.append(summary(folder, calls))
    return " ".join(notes) or None


def emit(note: Optional[str], event: str, payload: Dict[str, Any]) -> None:
    """Print the note in the shape this agent reads; nothing when there is none."""
    if not note:
        return
    copilot = (
        "toolName" in payload
        or "sessionId" in payload
        or any(v in os.environ for v in ("COPILOT_PLUGIN_DATA", "COPILOT_PLUGIN_ROOT", "COPILOT_CLI"))
    )
    out: Dict[str, Any] = (
        {"additionalContext": note}
        if copilot
        else {"hookSpecificOutput": {"hookEventName": event, "additionalContext": note}}
    )
    sys.stdout.write(json.dumps(out))


def main(argv: Sequence[str]) -> int:
    """Run one hook (`session` or `after-shell`) on the JSON on stdin -> 0, always."""
    mode = argv[1] if len(argv) > 1 else ""
    try:
        payload = json.loads(sys.stdin.read() or "{}")
    except ValueError:
        payload = {}
    if not isinstance(payload, dict):
        payload = {}
    try:
        if silenced():
            return 0
        if mode == "session":
            emit(session_note(), "SessionStart", payload)
        elif mode == "after-shell":
            # a failed command comes as PostToolUseFailure, and is answered as one
            event = str(payload.get("hook_event_name") or "PostToolUse")
            emit(after_shell_note(payload), event if event.startswith("PostToolUse") else "PostToolUse", payload)
    except Exception:  # noqa: BLE001 -- a hook never breaks the agent's session
        return 0
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
