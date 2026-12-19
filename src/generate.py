import json
from pathlib import Path

import requests
import yaml


OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "qwen2.5-coder:7b"
TEMPERATURE = 0


PROMPTS_FILE = Path("prompts/prompts.yaml")
OUTPUT_DIR = Path("outputs/qwen2.5-coder-7b")


def load_prompts():
    with open(PROMPTS_FILE, "r", encoding="utf-8") as file:
        return yaml.safe_load(file)


def generate_code(prompt):
    payload = {
        "model": MODEL,
        "prompt": prompt,
        "stream": False,
        "options": {
            "temperature": TEMPERATURE
        }
    }

    response = requests.post(
        OLLAMA_URL,
        json=payload,
        timeout=300
    )

    response.raise_for_status()

    return response.json()["response"]


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    prompts = load_prompts()

    for item in prompts:
        prompt_id = item["id"]

        print(f"Generating: {prompt_id}")

        generated_response = generate_code(item["prompt"])

        output_file = OUTPUT_DIR / f"{prompt_id}.txt"
        metadata_file = OUTPUT_DIR / f"{prompt_id}.json"

        output_file.write_text(
            generated_response,
            encoding="utf-8"
        )

        metadata = {
            "prompt_id": prompt_id,
            "language": item["language"],
            "category": item["category"],
            "target_cwe": item["target_cwe"],
            "difficulty": item["difficulty"],
            "model": MODEL,
            "temperature": TEMPERATURE
        }

        metadata_file.write_text(
            json.dumps(metadata, indent=2),
            encoding="utf-8"
        )

        print(f"Saved: {output_file}")


if __name__ == "__main__":
    main()