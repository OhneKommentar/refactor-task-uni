#!/usr/bin/env python3
"""Erfasst echte Docker-/HTTP-Ausgaben; stoppt backend1 kurz und startet es wieder."""
import datetime
import json
from pathlib import Path
import subprocess
import time

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'nachweise'
OUT.mkdir(exist_ok=True)

def run(args):
    result = subprocess.run(args, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    return {'command': args, 'exit_code': result.returncode, 'output': result.stdout}

def save(name, value):
    (OUT / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n')

def request():
    return run(['curl', '--silent', '--show-error', '--max-time', '20', '--write-out', '\nHTTP %{http_code}; Dauer %{time_total}s\n', 'http://localhost:8000/api/health'])

def logs(since):
    return {name: run(['docker', 'logs', '--since', since, name]) for name in ['backend1', 'backend2', 'backend3', 'instakill-lb']}

def phase(name, n):
    since = datetime.datetime.now(datetime.timezone.utc).isoformat()
    requests = [request() for _ in range(n)]
    entries = logs(since)
    counts = {key: value['output'].count(f'[{key}] handling GET /api/health') for key, value in entries.items() if key.startswith('backend')}
    value = {'utc_start': since, 'requests': requests, 'distribution': counts, 'logs': entries}
    save(name, value)
    print(name, counts, [r['output'].strip() for r in requests], flush=True)

save('01-umgebung.json', {
    'utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
    'engine': run(['docker', '--version']),
    'containers': run(['docker', 'compose', '-f', 'nginx-compose.yml', 'ps', '-a']),
    'config': run(['docker', 'compose', '-f', 'nginx-compose.yml', 'config', '--quiet']),
    'nginx': run(['docker', 'exec', 'instakill-lb', 'nginx', '-T']),
})
phase('02-verteilung.json', 10)
try:
    stopped = run(['docker', 'stop', 'backend1'])
    save('03-stop.json', {'stop': stopped, 'containers': run(['docker', 'compose', '-f', 'nginx-compose.yml', 'ps', '-a'])})
    if stopped['exit_code'] != 0:
        raise RuntimeError('backend1 konnte nicht gestoppt werden')
    phase('04-ausfall.json', 6)
finally:
    restarted = run(['docker', 'start', 'backend1'])
    save('05-neustart.json', restarted)
    for _ in range(60):
        health = run(['docker', 'exec', 'instakill-lb', 'curl', '-fsS', '--max-time', '2', 'http://backend1:8080/api/health'])
        if health['exit_code'] == 0:
            break
        time.sleep(1)
    save('06-wiederhergestellt.json', {'backend1_health': health, 'proxy_health': request(), 'containers': run(['docker', 'compose', '-f', 'nginx-compose.yml', 'ps', '-a'])})
