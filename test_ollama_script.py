import subprocess
cmd = [
    r'C:\Users\AI SERVER\AppData\Local\Programs\Ollama\ollama.exe',
    'run',
    'ayansh03/agribotv2:latest',
    'What is best for cotton in North Gujarat?',
    '--format',
    'json',
    '--hidethinking',
]
p = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
print('RC', p.returncode)
print('STDOUT', repr(p.stdout))
print('STDERR', repr(p.stderr))
