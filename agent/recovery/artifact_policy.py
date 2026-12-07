"""Canonical destination validation for durable agent artifacts (no remote actions)."""
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[2]


def durable_destination(path):
    path = Path(path).absolute()
    canonical = ROOT / 'agent'
    if '..' in path.parts or '.local-backups' in path.parts or not path.is_relative_to(canonical):
        raise ValueError('valuable agent artifacts must stay under canonical agent/')
    for component in (path, *path.parents):
        if component.is_symlink():
            raise ValueError('linked artifact destination rejected')
    relative = path.relative_to(ROOT).as_posix()
    result = subprocess.run(['git', '-C', str(ROOT), 'check-ignore', '--no-index', '-q', '--', relative], capture_output=True)
    if result.returncode != 1:
        raise ValueError('artifact destination is ignored or Git unavailable')
    return path
