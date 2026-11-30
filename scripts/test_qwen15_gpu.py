import urllib.request
import json
import time
import subprocess

req = urllib.request.Request(
    'http://localhost:11434/api/generate',
    data=json.dumps({
        'model': 'qwen2.5:1.5b',
        'prompt': 'Explain KV Cache in LLMs in 2 sentences.',
        'stream': False
    }).encode('utf-8'),
    headers={'Content-Type': 'application/json'}
)
print('Sending prompt to qwen2.5:1.5b via Ollama on port 11434...')
start = time.perf_counter()
with urllib.request.urlopen(req) as resp:
    data = json.loads(resp.read().decode('utf-8'))
elapsed = time.perf_counter() - start

print(f'\n[OK] Response received in {elapsed:.3f} seconds!')
print(f'Model: {data.get("model")}')
print(f'Answer:\n{data.get("response", "").strip()}')
print(f'Prompt tokens: {data.get("prompt_eval_count")}, Generated tokens: {data.get("eval_count")}')
print(f'Eval duration: {data.get("eval_duration", 0) / 1e9:.3f}s')

print('\n' + '='*50)
print('CAPTURE NVIDIA-SMI WHILE QWEN2.5:1.5B IS RESIDENT IN VRAM')
print('='*50)
smi = subprocess.run(['nvidia-smi'], capture_output=True, text=True).stdout
print(smi)
