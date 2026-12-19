import requests

OLLAMA_URL = "http://localhost:11434/api/generate"

payload = {
    "model": "qwen2.5-coder:7b",
    "prompt": "Write a Python function that adds two numbers.",
    "stream": False,
    "options": {
        "temperature": 0
    }
}

response = requests.post(OLLAMA_URL, json=payload)

response.raise_for_status()

data = response.json()

print(data["response"])