#!/usr/bin/env python3
"""Plant bugs one at a time and check whether a test suite catches them.

Works with any language: you pass the command that runs your tests.

    python3 mutation_runner.py --mutants mutants.json --cmd "npx jest" --root .

mutants.json is a list of objects:
    {"id": "ship-threshold", "file": "src/shipping.ts", "function": "shipping",
     "description": "Free shipping starts above 75 instead of at 75",
     "original": "if (sub >= 75)", "replacement": "if (sub > 75)"}

Each mutant is one exact text replacement. Its "original" text must appear exactly once
in its file. The runner edits the file in place, runs the test command, and restores the
file before the next mutant. A backup is kept so an interrupted run can be recovered:
running the script again restores any file left behind.

Exit code is 0 when the run completed (whatever the results), 2 on a usage or setup error.
"""

import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

BACKUP_DIR = ".verification-playbook/backup"


def restore_leftovers(root: Path) -> list[str]:
    """Restore files left modified by an interrupted earlier run."""
    restored = []
    backup_dir = root / BACKUP_DIR
    manifest = backup_dir / "manifest.json"
    if manifest.exists():
        entries = json.loads(manifest.read_text())
        for rel, backup_name in entries.items():
            (root / rel).write_bytes((backup_dir / backup_name).read_bytes())
            restored.append(rel)
        for p in backup_dir.iterdir():
            p.unlink()
        backup_dir.rmdir()
    return restored


def run_cmd(cmd: str, root: Path, timeout: int) -> tuple[str, str, float]:
    """Run the test command. Returns (status, output tail, seconds)."""
    start = time.time()
    try:
        # The command comes from the user running the audit, as in their own terminal.
        completed = subprocess.run(
            cmd,
            shell=True,
            cwd=root,
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
        )
    except subprocess.TimeoutExpired:
        return "timeout", "", time.time() - start
    output = (completed.stdout + completed.stderr).strip().splitlines()
    status = "pass" if completed.returncode == 0 else "fail"
    return status, "\n".join(output[-15:]), time.time() - start


def apply_and_test(m: dict, root: Path, cmd: str, timeout: int) -> dict:
    target = root / m["file"]
    if not target.is_file():
        return {**m, "status": "skipped", "reason": "file not found"}
    original_bytes = target.read_bytes()
    text = original_bytes.decode("utf-8")
    count = text.count(m["original"])
    if count != 1:
        return {
            **m,
            "status": "skipped",
            "reason": f"original text found {count} times, need 1",
        }
    if m["original"] == m["replacement"]:
        return {**m, "status": "skipped", "reason": "replacement is identical"}

    backup_dir = root / BACKUP_DIR
    backup_dir.mkdir(parents=True, exist_ok=True)
    (backup_dir / "file.bak").write_bytes(original_bytes)
    (backup_dir / "manifest.json").write_text(json.dumps({m["file"]: "file.bak"}))
    try:
        target.write_text(
            text.replace(m["original"], m["replacement"], 1), encoding="utf-8"
        )
        status, tail, seconds = run_cmd(cmd, root, timeout)
    finally:
        target.write_bytes(original_bytes)
        restore_leftovers(root)  # clears the backup now that the file is restored
    verdict = {"pass": "survived", "fail": "killed", "timeout": "killed"}[status]
    return {**m, "status": verdict, "seconds": round(seconds, 1), "output_tail": tail}


def report(results: list[dict], baseline_seconds: float) -> str:
    valid = [r for r in results if r["status"] in ("killed", "survived")]
    killed = sum(r["status"] == "killed" for r in valid)
    lines = [
        f"## Test trust audit: caught {killed} of {len(valid)} planted bugs",
        "",
        f"Baseline test run: passed in {baseline_seconds:.1f}s.",
        "",
        "| Result | Where | Planted bug |",
        "|---|---|---|",
    ]
    order = {"survived": 0, "killed": 1, "skipped": 2}
    for r in sorted(results, key=lambda r: order[r["status"]]):
        mark = {"survived": "MISSED", "killed": "caught", "skipped": "skipped"}[
            r["status"]
        ]
        where = r["file"] + (f" `{r['function']}`" if r.get("function") else "")
        note = f" ({r['reason']})" if r.get("reason") else ""
        lines.append(f"| {mark} | {where} | {r.get('description', r['id'])}{note} |")
    by_fn: dict[str, list[int]] = {}
    for r in valid:
        key = r["file"] + (f"::{r['function']}" if r.get("function") else "")
        by_fn.setdefault(key, [0, 0])
        by_fn[key][1] += 1
        by_fn[key][0] += r["status"] == "killed"
    lines += ["", "| Area | Caught | Status |", "|---|---|---|"]
    for key, (k, n) in sorted(by_fn.items()):
        lines.append(f"| {key} | {k} of {n} | {'verified' if k == n else 'at risk'} |")
    lines += [
        "",
        "A MISSED bug means no test failed when that change was planted. It is either a gap",
        "in the tests or an equivalent mutant (a change that cannot alter behaviour).",
    ]
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--mutants", required=True, help="JSON file with the planted bugs")
    ap.add_argument(
        "--cmd", required=True, help="command that runs the tests, e.g. 'pytest -q'"
    )
    ap.add_argument("--root", default=".", help="project root the command runs in")
    ap.add_argument("--timeout", type=int, default=300, help="seconds per test run")
    ap.add_argument("--json-out", help="write full results as JSON here")
    ap.add_argument("--report-out", help="write the markdown report here")
    args = ap.parse_args()

    root = Path(args.root).resolve()
    leftovers = restore_leftovers(root)
    if leftovers:
        print(f"Restored files left modified by an interrupted run: {leftovers}")

    try:
        mutants = json.loads(Path(args.mutants).read_text())
    except (OSError, json.JSONDecodeError) as e:
        print(f"Could not read mutants file: {e}", file=sys.stderr)
        return 2
    if not isinstance(mutants, list) or not mutants:
        print("Mutants file must be a non-empty JSON list", file=sys.stderr)
        return 2
    for i, m in enumerate(mutants):
        missing = [k for k in ("id", "file", "original", "replacement") if k not in m]
        if missing:
            print(f"Mutant {i} is missing {missing}", file=sys.stderr)
            return 2

    print(f"Baseline: running `{args.cmd}` in {root}")
    status, tail, baseline_seconds = run_cmd(args.cmd, root, args.timeout)
    if status != "pass":
        print(
            "The tests do not pass on the unchanged code, so planted bugs cannot be judged."
        )
        print("Fix or exclude the failing tests first. Last output:\n" + tail)
        return 2

    results = []
    for i, m in enumerate(mutants, 1):
        r = apply_and_test(m, root, args.cmd, args.timeout)
        results.append(r)
        print(f"[{i}/{len(mutants)}] {r['status']:8} {m['id']}")

    md = report(results, baseline_seconds)
    print("\n" + md)
    if args.report_out:
        Path(args.report_out).write_text(md + "\n")
    if args.json_out:
        Path(args.json_out).write_text(json.dumps(results, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
