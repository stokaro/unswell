"""Compare literal fenced invocations to a generated Markdown flag inventory."""

import re
import shlex
from collections import Counter, defaultdict

from compare_pages import lines

REFERENCE = "reference/command-flags.md"
HEADING = re.compile(r"^\*\*\x60(ptah(?:-compat)? [^\x60]+)\x60\*\*$")
OPTION = re.compile(r"--[a-z][a-z0-9-]*$")
EXAMPLE = re.compile(r"^(?:\$\s+)?(ptah(?:-compat)?\s+.+)$")


def registry(raw):
    flags = defaultdict(set)
    inherited = defaultdict(set)
    path = None
    for _, _, _, kind, s in lines(raw):
        if kind is not None:
            continue
        heading = HEADING.match(s)
        if heading:
            path = heading.group(1)
        if path and s.startswith("| \x60--"):
            names = re.findall(r"\x60(--[a-z][a-z0-9-]*)\x60", s.split("|")[1])
            flags[path].update(names)
            if "inherited by subcommands" in s:
                inherited[path].update(names)
    for path in flags:
        for parent, shared in inherited.items():
            if path.startswith(parent + " "):
                flags[path].update(shared)
    return dict(flags)


def commands(raw):
    prefix = ""
    number = 0
    last = 0
    for i, _, _, kind, line in lines(raw):
        if kind not in {"sh", "shell", "console", "bash", "zsh", "shellsession"}:
            prefix = ""
            continue
        if last + 1 != i:
            prefix = ""
        last = i
        line = line.strip()
        if not prefix:
            number = i
        if line.endswith("\\"):
            prefix += line[:-1] + " "
            continue
        command = EXAMPLE.fullmatch(prefix + line)
        prefix = ""
        if command:
            yield number, i, command.group(1)


def lookup(command, flags):
    try:
        parts = shlex.split(command, comments=True)
    except ValueError:
        return None
    if not parts or parts[0] not in ("ptah", "ptah-compat"):
        return None
    path = None
    index = 0
    for i in range(2, len(parts) + 1):
        if parts[i - 1].startswith("-"):
            break
        prefix = " ".join(parts[:i])
        if prefix in flags:
            path, index = prefix, i
    if path is None:
        return None
    seen = set()
    for arg in parts[index:]:
        if arg in ("--", "|", "&&", "||", ";", ">", ">>"):
            break
        opt = arg.partition("=")[0]
        if OPTION.fullmatch(opt) and opt not in {"--help", "--version"}:
            seen.add(opt)
    return path, sorted(seen), sorted(seen - flags[path])


def check(pages):
    flags = registry(pages[REFERENCE])
    if not flags:
        raise ValueError("missing flag inventory")
    counts = Counter(commands=len(flags))
    alerts = []
    for page, raw in pages.items():
        for line, last, cmd in commands(raw):
            counts["invocations"] += 1
            r = lookup(cmd, flags)
            if r is None:
                counts["unmatched"] += 1
                continue
            path, seen, missing = r
            counts["recognized"] += 1
            counts["checked"] += len(seen)
            for name in missing:
                alerts.append((page, line, last, path, name))
    return counts, alerts
