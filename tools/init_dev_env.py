#!/usr/bin/env python3
"""Initialize development and manage the user-scoped host adapter lifecycle."""
import os
import json
from pathlib import Path
import secrets
import string
import subprocess
import sys


def prepare_compose(root):
    from host_filesystem import mkdir, ws
    configuration = mkdir(root / 'backend/storage/makedocs/filesystem')
    with ws.directory(configuration) as directory:
        try:
            ws.read(directory, 'mounts.json', 1024 * 1024)
        except FileNotFoundError:
            if (configuration / 'access.json').exists() or (configuration / 'access.json').is_symlink():
                from prepare_docs_mounts import restore_access
                config = json.loads(ws.read(directory, 'access.json', 1024 * 1024)[0])
                restore_access(root, configuration, config)
                return
            try:
                ws.write_new(directory, 'mounts.json', b'{"services":{"backend":{}}}\n')
            except FileExistsError:
                ws.read(directory, 'mounts.json', 1024 * 1024)


def main():
    root = Path(__file__).resolve().parent.parent
    alphabet = string.ascii_letters + string.digits
    while True:
        password = ''.join(secrets.choice(alphabet) for _ in range(12))
        if all(any(c in group for c in password) for group in
               (string.ascii_uppercase, string.ascii_lowercase, string.digits)):
            break
    content = (root / '.env.example').read_text().replace(
        'replace_with_generated_password', password).replace(
        'replace_with_generated_rails_secret', secrets.token_hex(64))
    if hasattr(os, 'getuid') and os.uname().sysname == 'Linux':
        content = content.replace('LOCAL_UID=1000', f'LOCAL_UID={os.getuid()}').replace(
            'LOCAL_GID=1000', f'LOCAL_GID={os.getgid()}')
    try:
        fd = os.open(root / '.env', os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    except FileExistsError:
        print('Existing .env preserved.')
    else:
        with os.fdopen(fd, 'w') as target:
            target.write(content)
        print('Created local .env; credentials were not printed.')
    for folder in ('.dockerized-postgres',):
        (root / folder).mkdir(parents=True, exist_ok=True)
    if os.name != 'posix':
        raise SystemExit('The host filesystem adapter requires a POSIX environment; use WSL2 on Windows')
    from library_runtime import ensure, stop, wait_for_worker
    action = sys.argv[1] if len(sys.argv) > 1 else None
    if action not in (None, 'up', 'stop', 'down', 'restart', 'status'):
        raise SystemExit('Usage: python3 tools/init_dev_env.py [up|stop|down|restart|status] [Compose arguments]')
    if action in (None, 'up', 'restart'):
        # Reading the library needs neither model restoration nor an AI runtime.
        # MakeDocs verifies the installed approved model when it acquires AI.
        prepare_compose(root)
        subprocess.run(['docker', 'compose', 'config', '--quiet'], cwd=root, check=True)
        state = ensure(root)
        print('Host filesystem lifecycle ready (PID ' + str(state['pid']) + ').', flush=True)
    if action in ('up', 'stop', 'down', 'restart'):
        if action == 'down' and any(arg in ('-v', '--volumes', '--rmi') for arg in sys.argv[2:]):
            raise SystemExit('Destructive cleanup is not part of the application lifecycle')
        result = subprocess.run(['docker', 'compose', action, *sys.argv[2:]], cwd=root)
        if result.returncode:
            raise SystemExit(result.returncode)
        if action in ('up', 'restart'):
            running = subprocess.run(['docker', 'compose', 'ps', '-q', 'backend'], cwd=root,
                                     capture_output=True, text=True, check=True, timeout=10)
            if running.stdout.strip():
                worker = wait_for_worker(root)
                print('Host filesystem worker ready (PID ' + str(worker['pid']) + ').', flush=True)
        if action in ('stop', 'down'):
            # A partial frontend stop must not disable an otherwise running backend.
            running = subprocess.run(['docker', 'compose', 'ps', '-q', 'backend'], cwd=root,
                                     capture_output=True, text=True, timeout=10)
            if not running.stdout.strip():
                stop(root)
    elif action == 'status':
        from library_runtime import read_status, runtime_paths
        print(read_status(runtime_paths(root)[1]))


if __name__ == '__main__':
    main()
