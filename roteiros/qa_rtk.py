#!/usr/bin/env python3
"""Conservative command-output compactor for QA agents (no model or dependencies)."""
import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import sys

IMPORTANT = re.compile(r"\b(error|fail(?:ed|ure|ing)?|fatal|warning|warn|assertion|traceback|exception|panic|skipp?ed|xfailed)\b", re.I)


def compact_repeats(text):
    """Compress only consecutive, identical, non-diagnostic lines, reversibly in meaning."""
    lines = text.splitlines(keepends=True)
    output, i = [], 0
    while i < len(lines):
        j = i + 1
        while j < len(lines) and lines[j] == lines[i]:
            j += 1
        marker = f"[qa-rtk: {j - i - 1} identical consecutive lines omitted]\n"
        original = "".join(lines[i:j])
        proposed = lines[i] + marker
        if j - i > 1 and lines[i].endswith("\n") and not IMPORTANT.search(lines[i]) and len(proposed) < len(original):
            output.append(proposed)
        else:
            output.append(original)
        i = j
    return "".join(output)


def summarize_diff(text):
    """Opt-in: preserve every standard diff file/hunk header; explicitly omit patch bodies."""
    if not text.startswith("diff --git ") or re.search(r"^diff --(?:cc|combined) ", text, re.M):
        return text
    output = []
    in_hunk = False
    counts = [0, 0, 0]
    def flush():
        if any(counts):
            output.append(f"[qa-rtk: patch body omitted: +{counts[0]} -{counts[1]} context={counts[2]}; rerun --raw for exact content]\n")
            counts[:] = [0, 0, 0]
    for line in text.splitlines(keepends=True):
        if line.startswith("diff --git "):
            flush()
            in_hunk = False
        elif line.startswith("@@ "):
            flush()
            in_hunk = True
        elif in_hunk:
            if line.startswith(("+", "-", " ")):
                counts[{"+": 0, "-": 1, " ": 2}[line[0]]] += 1
                continue
            # Preserve unusual metadata or markers rather than trying to interpret.
            flush()
        output.append(line)
    flush()
    rendered = "".join(output)
    return rendered if len(rendered) < len(text) else text


def compact_stdout(stdout, returncode=0, profile="safe"):
    """Preserve all stdout on any command failure; never alter stderr."""
    if returncode or profile == "raw":
        return stdout
    if profile == "diff-summary":
        return summarize_diff(stdout)
    if profile == "safe":
        return compact_repeats(stdout)
    raise ValueError("unknown profile")


def _encode(text):
    return text.encode("utf-8", errors="surrogateescape")


def statistics(original_stdout, output_stdout, stderr):
    before = len(_encode(original_stdout)) + len(_encode(stderr))
    after = len(_encode(output_stdout)) + len(_encode(stderr))
    return {"input_bytes": before, "output_bytes": after, "bytes_saved": before - after,
            "reduction_percent": round((before - after) * 100 / before, 2) if before else 0.0,
            "token_estimate_note": "Byte reduction is measured; actual tokenizer savings are not measured."}


def _save_raw(directory, stdout, stderr):
    # No persistence unless explicitly requested; never overwrite existing files.
    for name, content in (("stdout.log", stdout), ("stderr.log", stderr)):
        fd = os.open(directory / name, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, "wb") as handle:
            handle.write(content)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", choices=("safe", "diff-summary", "raw"), default="safe")
    parser.add_argument("--raw", action="store_true", help="Bypass compaction entirely")
    parser.add_argument("--stats", action="store_true", help="Print measured byte savings to stderr")
    parser.add_argument("--raw-dir", type=Path, help="Create a NEW private directory for raw logs; may contain secrets")
    parser.add_argument("command", nargs=argparse.REMAINDER)
    args = parser.parse_args(argv)
    command = args.command[1:] if args.command[:1] == ["--"] else args.command
    if not command:
        parser.error("provide a command after --")
    profile = "raw" if args.raw else args.profile
    if profile == "diff-summary" and not (Path(command[0]).name in ("git", "git.exe") and command[1:2] == ["diff"]):
        parser.error("diff-summary is restricted to git diff; use safe or raw for other commands")
    if args.raw_dir:
        try:
            args.raw_dir.mkdir(mode=0o700)
        except OSError as exc:
            parser.error(f"cannot create new raw directory: {exc}")
    try:
        result = subprocess.run(command, shell=False, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False)
    except OSError as exc:
        print(f"qa-rtk: command could not start: {exc}", file=sys.stderr)
        return 127 if isinstance(exc, FileNotFoundError) else 126
    stdout = result.stdout.decode("utf-8", errors="surrogateescape")
    stderr = result.stderr.decode("utf-8", errors="surrogateescape")
    output = compact_stdout(stdout, result.returncode, profile)
    # Raw command diagnostics, including stderr, are never compacted.
    sys.stdout.buffer.write(_encode(output))
    sys.stdout.buffer.flush()
    sys.stderr.buffer.write(result.stderr)
    sys.stderr.buffer.flush()
    raw_error = False
    if args.raw_dir:
        try:
            _save_raw(args.raw_dir, result.stdout, result.stderr)
        except OSError as exc:
            print(f"qa-rtk: raw log could not be saved: {exc}", file=sys.stderr)
            raw_error = True
    if args.stats:
        print("\nqa-rtk stats: " + json.dumps(statistics(stdout, output, stderr)), file=sys.stderr)
    code = result.returncode if result.returncode >= 0 else 128 - result.returncode
    return code or (1 if raw_error else 0)


if __name__ == "__main__":
    raise SystemExit(main())
