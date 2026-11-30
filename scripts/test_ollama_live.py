import urllib.request
import json
import time

url = "http://localhost:11434/v1/chat/completions"
payload = {
    "model": "qwen2.5:0.5b",
    "messages": [{"role": "user", "content": "What is the capital of France? Answer in one word."}],
    "temperature": 0.0,
    "max_tokens": 10
}

data = json.dumps(payload).encode("utf-8")
req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})

start = time.perf_counter()
with urllib.request.urlopen(req) as response:
    result = json.loads(response.read().decode("utf-8"))
latency_ms = (time.perf_counter() - start) * 1000

print(f"Ollama Response: {result['choices'][0]['message']['content'].strip()}")
print(f"Tokens: Prompt {result.get('usage', {}).get('prompt_tokens')}, Completion {result.get('usage', {}).get('completion_tokens')}")
print(f"Latency: {latency_ms:.2f} ms")
