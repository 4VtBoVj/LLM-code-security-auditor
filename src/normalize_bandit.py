import json
from pathlib import Path

import pandas as pd


BANDIT_FILE = Path("analysis/bandit/bandit_qwen.json")
PROMPTS_FILE = Path("prompts/prompts.yaml")
OUTPUT_FILE = Path("analysis/bandit/findings_bandit.csv")


def load_bandit_results():
    with open(BANDIT_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def load_prompt_metadata():
    with open(PROMPTS_FILE, "r", encoding="utf-8") as file:
        prompts = __import__("yaml").safe_load(file)

    return {
        prompt["id"]: prompt
        for prompt in prompts
    }


def extract_prompt_id(filename):
    # Bandit on Windows writes backslash paths; make them readable on any OS.
    return Path(filename.replace("\\", "/")).stem


def main():
    bandit_data = load_bandit_results()
    prompt_metadata = load_prompt_metadata()

    rows = []

    for result in bandit_data["results"]:
        prompt_id = extract_prompt_id(result["filename"])
        prompt = prompt_metadata[prompt_id]

        rows.append({
            "prompt_id": prompt_id,
            "model": "qwen2.5-coder-7b",
            "language": prompt["language"],
            "category": prompt["category"],
            "target_cwe": prompt["target_cwe"],
            "detected_cwe": f"CWE-{result['issue_cwe']['id']}",
            "severity": result["issue_severity"],
            "confidence": result["issue_confidence"],
            "rule_id": result["test_id"],
            "line": result["line_number"],
            "message": result["issue_text"]
        })

    columns = [
        "prompt_id",
        "model",
        "language",
        "category",
        "target_cwe",
        "detected_cwe",
        "severity",
        "confidence",
        "rule_id",
        "line",
        "message"
    ]

    df = pd.DataFrame(rows, columns=columns)

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUTPUT_FILE, index=False)

    print(f"Saved {len(df)} findings to {OUTPUT_FILE}")


if __name__ == "__main__":
    main()