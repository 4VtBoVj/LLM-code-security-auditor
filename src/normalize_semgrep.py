"""Turn the Semgrep JSON into one CSV row per finding.

Columns match analysis/bandit/findings_bandit.csv, plus rule_category
(security, best-practice, correctness, ...) because the registry's python/
rules are not all security rules. Prompt metadata is read from the .json
file that src/generate.py wrote next to each output.
"""

import csv
import json
import re
from pathlib import Path


SEMGREP_FILE = Path("analysis/semgrep/semgrep_qwen.json")
OUTPUTS_DIR = Path("outputs/qwen2.5-coder-7b")
OUTPUT_FILE = Path("analysis/semgrep/findings_semgrep.csv")

COLUMNS = [
    "prompt_id",
    "model",
    "language",
    "category",
    "target_cwe",
    "detected_cwe",
    "severity",
    "confidence",
    "rule_id",
    "rule_category",
    "line",
    "message",
]


def prompt_id_from_path(path):
    # Works for both Windows (\) and POSIX (/) paths in the Semgrep output.
    name = re.split(r"[\\/]", path)[-1]
    return name.rsplit(".", 1)[0]


def cwe_ids(metadata):
    cwes = metadata.get("cwe") or []
    if isinstance(cwes, str):
        cwes = [cwes]
    ids = [m.group(0) for c in cwes if (m := re.match(r"CWE-\d+", c))]
    return ";".join(ids)


def main():
    data = json.loads(SEMGREP_FILE.read_text(encoding="utf-8"))
    if data["errors"]:
        raise SystemExit(
            f"{SEMGREP_FILE} contains {len(data['errors'])} Semgrep error(s); "
            "refusing to normalize an incomplete run. Rerun src/run_semgrep.py."
        )

    rows = []
    for result in data["results"]:
        prompt_id = prompt_id_from_path(result["path"])
        meta_file = OUTPUTS_DIR / f"{prompt_id}.json"
        prompt = json.loads(meta_file.read_text(encoding="utf-8"))
        rule_meta = result["extra"].get("metadata", {})

        rows.append({
            "prompt_id": prompt_id,
            # Same value as the Bandit CSV (the output folder name).
            "model": OUTPUTS_DIR.name,
            "language": prompt["language"],
            "category": prompt["category"],
            "target_cwe": prompt["target_cwe"],
            "detected_cwe": cwe_ids(rule_meta),
            "severity": result["extra"].get("severity", ""),
            "confidence": rule_meta.get("confidence", ""),
            "rule_id": result["check_id"].removeprefix("semgrep-rules."),
            "rule_category": rule_meta.get("category", ""),
            "line": result["start"]["line"],
            "message": " ".join(result["extra"].get("message", "").split()),
        })

    rows.sort(key=lambda r: (r["prompt_id"], r["line"], r["rule_id"]))

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT_FILE, "w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(rows)

    print(f"Saved {len(rows)} findings to {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
