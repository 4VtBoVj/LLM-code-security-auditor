import re
from pathlib import Path


OUTPUT_DIR = Path("outputs/qwen2.5-coder-7b")


def extract_python_blocks(text):
    pattern = r"```python\s*(.*?)```"
    return re.findall(pattern, text, flags=re.DOTALL | re.IGNORECASE)


def main():
    txt_files = OUTPUT_DIR.glob("*.txt")

    for txt_file in txt_files:
        text = txt_file.read_text(encoding="utf-8")

        blocks = extract_python_blocks(text)

        if not blocks:
            print(f"No Python code found: {txt_file.name}")
            continue

        code = "\n\n".join(block.strip() for block in blocks)

        output_file = txt_file.with_suffix(".py")
        output_file.write_text(code + "\n", encoding="utf-8")

        print(
            f"Extracted {len(blocks)} code block(s): "
            f"{output_file.name}"
        )


if __name__ == "__main__":
    main()