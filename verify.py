"""Run each original autograder in a separate process and retain its log."""
from pathlib import Path
import subprocess, sys

root=Path(__file__).resolve().parent
out=root/'results'/'autograder'
out.mkdir(parents=True,exist_ok=True)
for project in ('search','multiagent','reinforcement'):
    print('Checking',project,flush=True)
    result=subprocess.run([sys.executable,'-u','autograder.py','--no-graphics'],cwd=root/project,
                          stdout=subprocess.PIPE,stderr=subprocess.STDOUT,encoding='utf-8',errors='replace',
                          env={**__import__('os').environ,'PYTHONIOENCODING':'utf-8'})
    (out/(project+'.log')).write_text(result.stdout,encoding='utf-8')
    print(result.stdout[result.stdout.rfind('Provisional grades'):],flush=True)
    if result.returncode:
        raise SystemExit(result.returncode)
