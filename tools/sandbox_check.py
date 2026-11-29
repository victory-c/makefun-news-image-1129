# SPDX-License-Identifier: MIT
"""Development-only exact sandbox test, using the kit's pinned Python image.

Usage: python3 tools/sandbox_check.py --sudo --output <new scratch directory>
Requires Docker and an already available pinned image. Never deletes artifacts.
"""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import time

ROOT = Path(__file__).resolve().parents[1]
IMAGE = 'python@sha256:d98cc29d3266e535dd9da1099688d9cb3ca4753813571e071763d17725460962'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sudo',action='store_true')
    parser.add_argument('--output',type=Path,required=True)
    args = parser.parse_args()
    base = args.output.resolve()
    base.mkdir(parents=True,exist_ok=False)
    snapshot = base/'bot'
    snapshot.mkdir()
    archive = subprocess.Popen(['git','-C',str(ROOT),'archive','HEAD'],stdout=subprocess.PIPE)
    subprocess.run(['tar','-xf','-','-C',str(snapshot)],stdin=archive.stdout,check=True)
    archive.stdout.close()
    if archive.wait() != 0:
        raise RuntimeError('git archive failed')
    for path in [snapshot,*snapshot.rglob('*')]:
        path.chmod(0o555 if path.is_dir() else 0o444)
    docker = ['sudo','-n','docker'] if args.sudo else ['docker']
    expected = hashlib.sha256((snapshot/'preview.png').read_bytes()).hexdigest()
    results = []
    for number in (1,2):
        output = base/f'out-{number}'
        output.mkdir()
        output.chmod(0o777)
        command = docker+[
            'run','--rm','--network','none','--cap-drop','ALL',
            '--security-opt','no-new-privileges','--read-only',
            '--tmpfs','/tmp:rw,size=256m','-u','65534:65534',
            '--memory','512m','--memory-swap','512m','--cpus','1',
            '--pids-limit','64','--workdir','/',
            '-v',f'{snapshot}:/bot:ro','-v',f'{output}:/output',
            '--entrypoint','/usr/bin/env',IMAGE,'-i',
            'PATH=/usr/local/bin:/usr/bin:/bin','TZ=UTC',
            'PYTHONHASHSEED=0','LANG=C.UTF-8',
            'MAKEFUN_BOT_DIR=/bot','MAKEFUN_OUTPUT_DIR=/output',
            '/usr/bin/timeout','60','python3','-P','-s','/bot/main.py',
        ]
        start = time.monotonic()
        process = subprocess.run(command,capture_output=True,text=True,timeout=80)
        elapsed = time.monotonic()-start
        if process.returncode != 0:
            raise RuntimeError(f'Run {number}: exit {process.returncode}: {process.stderr}')
        if sorted(p.name for p in output.iterdir()) != ['entry.png']:
            raise RuntimeError('Unexpected output files')
        png = (output/'entry.png').read_bytes()
        digest = hashlib.sha256(png).hexdigest()
        if digest != expected:
            raise RuntimeError('Container image differs from committed preview')
        results.append({
            'run':number,'exit':process.returncode,
            'seconds_including_startup':round(elapsed,3),
            'png_bytes':len(png),'sha256':digest,'stdout':process.stdout.strip(),
        })
    result = {
        'commit':subprocess.check_output(['git','-C',str(ROOT),'rev-parse','HEAD'],text=True).strip(),
        'image':IMAGE,'uid':65534,'cwd':'/','env':'env -i',
        'network':'none','bot':'read-only','memory_mb':512,
        'timeout_seconds':60,'runs':results,
    }
    text = json.dumps(result,indent=2)+'\n'
    (base/'result.json').write_text(text)
    print(text,end='')


if __name__ == '__main__':
    main()
