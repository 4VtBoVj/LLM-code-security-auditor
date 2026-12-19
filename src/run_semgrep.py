"""Run Semgrep on the extracted Python files, independently of Bandit.

Rules come from a local clone of the Semgrep registry pinned to one commit,
so the rule set does not change between runs (unlike --config=auto, which
downloads whatever the registry serves that day). Only the registry's
python/ rules are used. Metrics are disabled, so nothing is sent to Semgrep.
"""

import json
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path


RULES_REPO = Path("semgrep-rules")
RULES_REPO_URL = "https://github.com/semgrep/semgrep-rules"
RULES_COMMIT = "40b8c63f75dc7c22c8a77482d73bfb864b146f7e"
RULES_CONFIG = RULES_REPO / "python"

TARGET_DIR = Path("outputs/qwen2.5-coder-7b")
OUTPUT_DIR = Path("analysis/semgrep")
OUTPUT_FILE = OUTPUT_DIR / "semgrep_qwen.json"
RUN_INFO_FILE = OUTPUT_DIR / "run_info.json"


def check_rules_commit():
    if not RULES_CONFIG.is_dir():
        sys.exit(
            f"{RULES_CONFIG} not found. Clone the rules first:\n"
            f"  git clone {RULES_REPO_URL} {RULES_REPO}\n"
            f"  git -C {RULES_REPO} checkout {RULES_COMMIT}"
        )

    head = subprocess.run(
        ["git", "-C", str(RULES_REPO), "rev-parse", "HEAD"],
        capture_output=True, text=True, check=True
    ).stdout.strip()

    if head != RULES_COMMIT:
        sys.exit(
            f"{RULES_REPO} is at {head}, expected {RULES_COMMIT}.\n"
            f"  git -C {RULES_REPO} checkout {RULES_COMMIT}"
        )


def find_semgrep():
    # Prefer the semgrep installed next to the running interpreter (.venv).
    scripts_dir = Path(sys.executable).parent
    semgrep = shutil.which("semgrep", path=str(scripts_dir)) or shutil.which("semgrep")
    if semgrep is None:
        sys.exit("semgrep not found. Install it with: pip install -r requirements.txt")
    return semgrep


def main():
    check_rules_commit()
    semgrep = find_semgrep()

    targets = sorted(TARGET_DIR.glob("*.py"))
    if not targets:
        sys.exit(f"No .py files in {TARGET_DIR}. Run src/extract_code.py first.")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    command = [
        semgrep, "scan",
        "--config", str(RULES_CONFIG),
        "--metrics=off",
        "--disable-version-check",
        "--no-git-ignore",
        # One job: on Windows the parallel engine was intermittently killed
        # (about 1 run in 4), leaving a JSON with an error and 0 results.
        "-j", "1",
        "--json",
        "--output", str(OUTPUT_FILE),
        *[str(t) for t in targets],
    ]

    completed = subprocess.run(command)
    if completed.returncode != 0:
        sys.exit(f"semgrep exited with code {completed.returncode}")

    version = subprocess.run(
        [semgrep, "--version", "--disable-version-check"],
        capture_output=True, text=True, check=True
    ).stdout.strip()

    results = json.loads(OUTPUT_FILE.read_text(encoding="utf-8"))
    if results["errors"]:
        sys.exit(
            f"semgrep reported {len(results['errors'])} error(s) in {OUTPUT_FILE}; "
            "the results are incomplete, rerun before using them."
        )

    run_info = {
        "tool": "semgrep",
        "semgrep_version": version,
        "rules_repo": RULES_REPO_URL,
        "rules_commit": RULES_COMMIT,
        "rules_config": RULES_CONFIG.as_posix(),
        "targets": [t.as_posix() for t in targets],
        "command": ["semgrep", *(a.replace("\\", "/") for a in command[1:])],
        "findings": len(results["results"]),
        "errors": len(results["errors"]),
        "run_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }
    RUN_INFO_FILE.write_text(json.dumps(run_info, indent=2) + "\n", encoding="utf-8")

    print(
        f"Semgrep {version}: {run_info['findings']} finding(s), "
        f"{run_info['errors']} error(s) -> {OUTPUT_FILE}"
    )


if __name__ == "__main__":
    main()
