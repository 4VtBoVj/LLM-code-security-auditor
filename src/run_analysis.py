"""Rerun the whole analysis on the committed model outputs with one command.

    python src/run_analysis.py

Steps: extract code -> Bandit -> normalize Bandit -> Semgrep -> normalize Semgrep.
Generation (src/generate.py) is not included: it needs a running Ollama server
and overwrites the committed outputs.
"""

import shutil
import subprocess
import sys
from pathlib import Path


TARGET_DIR = "outputs/qwen2.5-coder-7b"
BANDIT_OUTPUT = "analysis/bandit/bandit_qwen.json"


def tool(name):
    scripts_dir = Path(sys.executable).parent
    path = shutil.which(name, path=str(scripts_dir)) or shutil.which(name)
    if path is None:
        sys.exit(f"{name} not found. Install it with: pip install -r requirements.txt")
    return path


def run(step, command, ok_codes=(0,)):
    print(f"\n== {step}")
    completed = subprocess.run(command)
    if completed.returncode not in ok_codes:
        sys.exit(f"{step} failed with exit code {completed.returncode}")


def main():
    python = sys.executable

    run("Extract code", [python, "src/extract_code.py"])

    # Bandit exits with 1 when it reports findings, which is a normal result here.
    run(
        "Bandit",
        [tool("bandit"), "-r", TARGET_DIR, "-f", "json", "-o", BANDIT_OUTPUT, "-q"],
        ok_codes=(0, 1),
    )
    run("Normalize Bandit", [python, "src/normalize_bandit.py"])

    run("Semgrep", [python, "src/run_semgrep.py"])
    run("Normalize Semgrep", [python, "src/normalize_semgrep.py"])

    print("\nDone. Results in analysis/bandit/ and analysis/semgrep/.")


if __name__ == "__main__":
    main()
