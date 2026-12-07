#!/usr/bin/env python3
"""Prepare and restore lossless, portable byte partitions; no LFS required."""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import shutil
import sys
import re
import tempfile
from pathlib import PurePosixPath

from artifact_policy import durable_destination
from bootstrap import ROOT, check_knowledge, check_store, contained, embedded_metadata, model_metadata, publish_manifests, verify_file, load_manifest

CHUNK_BYTES = 40_000_000
LEGACY_CHUNK_BYTES = 256 * 1024 * 1024
BUFFER_BYTES = 1024 * 1024


def _pack_entry(source, target, relative, destination, artifact_type, provenance, chunk_bytes):
    source = contained(ROOT, source.relative_to(ROOT).as_posix())
    before = source.stat()
    entry = {'path': relative, 'original_filename': source.name,
             'original_repository_path': source.relative_to(ROOT).as_posix(),
             'size': before.st_size, 'sha256': '', 'max_part_bytes': chunk_bytes,
             'reconstruction_destination': destination, 'artifact_type': artifact_type,
             'provenance': provenance, 'mode': oct(before.st_mode & 0o777),
             'reconstruction_mechanism': 'agent/recovery/bundle.py:restore', 'parts': []}
    digest = hashlib.sha256()
    # Source hash is determined before writing; stability checked again afterwards.
    with source.open('rb') as stream:
        for block in iter(lambda: stream.read(BUFFER_BYTES), b''):
            digest.update(block)
    entry['sha256'] = digest.hexdigest()
    if shutil.disk_usage(target).free < before.st_size + 16 * BUFFER_BYTES:
        raise ValueError('insufficient space for complete partition set')
    (target / 'parts').mkdir(exist_ok=True)
    with source.open('rb') as src:
        remaining = before.st_size
        number = 0
        while remaining:
            relative_part = 'parts/' + entry['sha256'] + f'.part-{number:06d}'
            amount = min(chunk_bytes, remaining)
            checksum = hashlib.sha256()
            with contained(target, relative_part).open('xb') as dst:
                left = amount
                while left:
                    block = src.read(min(BUFFER_BYTES, left))
                    if not block:
                        raise ValueError('source ended while packing')
                    dst.write(block)
                    checksum.update(block)
                    left -= len(block)
                dst.flush()
                os.fsync(dst.fileno())
            entry['parts'].append({'path': relative_part, 'size': amount,
                                   'sha256': checksum.hexdigest()})
            remaining -= amount
            number += 1
        if src.read(1):
            raise ValueError('source grew while packing')
    after = source.stat()
    if (before.st_size, before.st_mtime_ns, before.st_ino) != (after.st_size, after.st_mtime_ns, after.st_ino):
        raise ValueError('source changed while packing; original retained')
    entry['total_parts'] = len(entry['parts'])
    return entry


def _write_index(lock, index, target):
    verify_bundle(lock, index, target)
    with (target / 'bundle.json').open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(index, stream, indent=2)
        stream.write('\n')
        stream.flush()
        os.fsync(stream.fileno())
    return index


def pack(lock, source, target, chunk_bytes=CHUNK_BYTES):
    target = durable_destination(target)
    if type(chunk_bytes) is not int or not 1 <= chunk_bytes <= CHUNK_BYTES:
        raise ValueError('invalid bundle part size')
    check_store(lock, source)
    target.mkdir(exist_ok=False)
    index = {'schema_version': 2, 'model_digest': lock['model']['runtime_digest'],
             'chunk_bytes': chunk_bytes, 'artifacts': []}
    for entry in lock['model']['blobs']:
        index['artifacts'].append(_pack_entry(
            contained(source, entry['path']), target, entry['path'],
            'ollama/models/' + entry['path'], entry.get('media_type', 'ollama-blob'),
            {'model': lock['model']['name'], 'runtime_digest': lock['model']['runtime_digest'],
             'license': 'embedded original Ollama license blob; existing private recovery artifact'}, chunk_bytes))
    return _write_index(lock, index, target)


def pack_file(lock, source, target, relative, destination=None):
    target = durable_destination(target)
    target.mkdir(exist_ok=False)
    index = {'schema_version': 2, 'model_digest': None, 'chunk_bytes': CHUNK_BYTES,
             'artifacts': [_pack_entry(source, target, destination or relative, destination or relative,
                'research-jsonl' if source.suffix == '.jsonl' else 'binary-artifact',
                {'origin': 'existing private Engineering Library artifact; bytes unchanged',
                 'publication': 'private repository only; no public transfer authorized'}, CHUNK_BYTES)]}
    return _write_index(lock, index, target)


def portable_path(value):
    if (not isinstance(value, str) or not value or '\\' in value or ':' in value
            or '\x00' in value or any(ord(c) < 32 for c in value)):
        raise ValueError('invalid portable artifact path')
    path = PurePosixPath(value)
    if (path.is_absolute() or '..' in path.parts or path.as_posix() != value
            or any(part.endswith((' ', '.')) for part in path.parts)):
        raise ValueError('unsafe artifact path')
    return path


def layout_v2(lock, index):
    chunk = index.get('chunk_bytes')
    entries = index.get('artifacts')
    if type(chunk) is not int or not 1 <= chunk <= CHUNK_BYTES or not isinstance(entries, list) or not entries:
        raise ValueError('invalid byte bundle inventory or size')
    paths, destinations, part_paths = set(), set(), set()
    for entry in entries:
        if not isinstance(entry, dict):
            raise ValueError('invalid artifact')
        for key in ('path', 'original_repository_path', 'reconstruction_destination'):
            portable_path(entry.get(key))
        path = entry['path'].casefold()
        destination = entry['reconstruction_destination'].casefold()
        if path in paths or destination in destinations:
            raise ValueError('duplicate artifact path')
        if any(path.startswith(p + '/') or p.startswith(path + '/') for p in paths):
            raise ValueError('overlapping artifact path')
        paths.add(path)
        destinations.add(destination)
        if (type(entry.get('size')) is not int or entry['size'] < 0
                or not re.fullmatch('[0-9a-f]{64}', str(entry.get('sha256', '')))
                or not re.fullmatch('0o[0-7]{3}', str(entry.get('mode', '')))
                or not entry.get('artifact_type') or not isinstance(entry.get('provenance'), dict)
                or entry.get('original_filename') != PurePosixPath(entry['original_repository_path']).name
                or entry.get('max_part_bytes') != chunk
                or entry.get('reconstruction_mechanism') != 'agent/recovery/bundle.py:restore'):
            raise ValueError('invalid artifact identity metadata')
        parts = entry.get('parts')
        if not isinstance(parts, list) or type(entry.get('total_parts')) is not int or entry['total_parts'] != len(parts):
            raise ValueError('invalid part count')
        remaining = entry['size']
        for number, part in enumerate(parts):
            expected = 'parts/' + entry['sha256'] + f'.part-{number:06d}'
            if (not isinstance(part, dict) or part.get('path') != expected
                    or expected in part_paths or remaining <= 0 or type(part.get('size')) is not int
                    or part['size'] != min(chunk, remaining)
                    or not re.fullmatch('[0-9a-f]{64}', str(part.get('sha256', '')))):
                raise ValueError('invalid part order, size or checksum metadata')
            part_paths.add(expected)
            remaining -= part['size']
        if remaining:
            raise ValueError('missing parts')
    if index.get('model_digest') is not None:
        model_metadata(lock)
        if index['model_digest'] != lock['model']['runtime_digest']:
            raise ValueError('model digest mismatch')
        expected = {e['path']: (e['size'], e['sha256']) for e in lock['model']['blobs']}
        if {e['path']: (e['size'], e['sha256']) for e in entries} != expected:
            raise ValueError('model inventory mismatch')
        if any(e['reconstruction_destination'] != 'ollama/models/' + e['path'] for e in entries):
            raise ValueError('model runtime destination mismatch')
    elif any(e['path'] != e['reconstruction_destination']
             or not e['original_repository_path'].startswith('agent/research/')
             or not e['path'].startswith('backend/storage/makedocs/recovered-artifacts/agent/research/') for e in entries):
        raise ValueError('generic recovery destination outside canonical research')
    return entries


def bundle_layout(lock, index):
    """Validate every index entry before any model payload is read."""
    if isinstance(index, dict) and type(index.get('schema_version')) is int and index['schema_version'] == 2:
        return layout_v2(lock, index)
    model_metadata(lock)
    if (not isinstance(index, dict)
            or type(index.get('schema_version')) is not int
            or index['schema_version'] != 1
            or index.get('model_digest') != lock['model']['runtime_digest']):
        raise ValueError('bundle model identity mismatch')
    chunk_bytes = index.get('chunk_bytes')
    if type(chunk_bytes) is not int or not 1 <= chunk_bytes <= LEGACY_CHUNK_BYTES:
        raise ValueError('invalid bundle part size')
    expected = {entry['path']: entry for entry in lock['model']['blobs']}
    entries = index.get('artifacts')
    if (not isinstance(entries, list)
            or any(not isinstance(entry, dict) for entry in entries)):
        raise ValueError('invalid bundle artifact inventory')
    if len(entries) != len(expected) or {e['path'] for e in entries} != set(expected):
        raise ValueError('bundle artifact inventory mismatch')
    for artifact in entries:
        entry = expected[artifact['path']]
        if (type(artifact.get('size')) is not int
                or any(artifact.get(key) != entry[key] for key in ('size', 'sha256'))
                or not isinstance(artifact.get('parts'), list)):
            raise ValueError('bundle artifact identity mismatch')
        remaining = entry['size']
        for number, part in enumerate(artifact['parts']):
            relative = 'parts/' + entry['sha256'] + f'.part-{number:06d}'
            if (not isinstance(part, dict) or type(part.get('size')) is not int
                    or remaining <= 0 or part.get('path') != relative
                    or part['size'] != min(chunk_bytes, remaining)
                    or not isinstance(part.get('sha256'), str)
                    or len(part['sha256']) != 64
                    or any(char not in '0123456789abcdef' for char in part['sha256'])):
                raise ValueError('bundle part layout mismatch')
            remaining -= part['size']
        if remaining:
            raise ValueError('incomplete bundle part inventory')
    return entries


def open_part(source, artifact, part, number, chunk_bytes, embedded):
    path = contained(source, part['path'])
    if path.exists() or artifact['path'] not in embedded:
        # A present corrupt part is always refused, never replaced by Git bytes.
        verify_file(path, part)
        return path.open('rb')
    raw = embedded[artifact['path']]
    offset = number * chunk_bytes
    data = raw[offset:offset + part['size']]
    if len(data) != part['size'] or hashlib.sha256(data).hexdigest() != part['sha256']:
        raise ValueError('embedded configuration part checksum mismatch')
    return io.BytesIO(data)


def verify_bundle(lock, index, source):
    entries = bundle_layout(lock, index)
    embedded = {} if index.get('schema_version') == 2 else embedded_metadata(lock['model'])
    for artifact in entries:
        digest = hashlib.sha256()
        for number, part in enumerate(artifact['parts']):
            with open_part(source, artifact, part, number, index['chunk_bytes'], embedded) as stream:
                for block in iter(lambda: stream.read(BUFFER_BYTES), b''):
                    digest.update(block)
        if digest.hexdigest() != artifact['sha256']:
            raise ValueError('reassembled artifact checksum mismatch')


def restore_bundle(lock, index, source, target):
    verify_bundle(lock, index, source)
    embedded = {} if index.get('schema_version') == 2 else embedded_metadata(lock['model'])
    contained(target, 'probe')
    target.mkdir(parents=True, exist_ok=True)
    for artifact in index['artifacts']:
        destination = contained(target, artifact['path'])
        destination.parent.mkdir(parents=True, exist_ok=True)
        if destination.exists():
            verify_file(destination, artifact)
            if 'mode' in artifact and os.name != 'nt':
                destination.chmod(int(artifact['mode'], 8))
            continue
        fd, name = tempfile.mkstemp(prefix='.reconstruct-', dir=destination.parent)
        temporary = Path(name)
        try:
            with os.fdopen(fd, 'wb') as dst:
                for number, part in enumerate(artifact['parts']):
                    with open_part(source, artifact, part, number, index['chunk_bytes'], embedded) as src:
                        shutil.copyfileobj(src, dst, BUFFER_BYTES)
                dst.flush()
                os.fsync(dst.fileno())
            temporary.chmod(int(artifact.get('mode', '0o644'), 8))
            verify_file(temporary, artifact)
            if destination.exists():
                verify_file(destination, artifact)
            else:
                os.replace(temporary, destination)
        finally:
            temporary.unlink(missing_ok=True)
    if index.get('model_digest') is not None:
        # Publish activation only after every blob is complete; repeated restores are safe.
        from bootstrap import model_metadata as metadata
        model, raw = metadata(lock)
        for link in model.get('manifest_links', []):
            path = target / link['path']
            if path.is_symlink():
                if os.readlink(path) != link['target']:
                    raise ValueError('existing model link mismatch')
                continue
            parent = contained(target, str(PurePosixPath(link['path']).parent))
            parent.mkdir(parents=True, exist_ok=True)
            path.symlink_to(link['target'])
        manifest = contained(target, model['manifest_path'])
        if manifest.exists():
            if manifest.read_bytes() != raw:
                raise ValueError('existing model manifest mismatch')
        else:
            manifest.parent.mkdir(parents=True, exist_ok=True)
            fd, name = tempfile.mkstemp(prefix='.activate-', dir=manifest.parent)
            try:
                with os.fdopen(fd, 'wb') as stream:
                    stream.write(raw)
                    stream.flush()
                    os.fsync(stream.fileno())
                os.replace(name, manifest)
            finally:
                Path(name).unlink(missing_ok=True)
        check_store(lock, target)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['pack', 'verify', 'restore'])
    parser.add_argument('--bundle', type=Path, required=True)
    parser.add_argument('--manifest', type=Path)
    parser.add_argument('--lock', type=Path)
    parser.add_argument('--file', type=Path)
    parser.add_argument('--destination')
    parser.add_argument('--store', type=Path, default=ROOT / 'ollama/models')
    args = parser.parse_args()
    lock = load_manifest(args.lock)
    check_knowledge(lock)
    if args.action == 'pack':
        index = (pack_file(lock, args.file.absolute(), args.bundle.absolute(), args.file.absolute().relative_to(ROOT).as_posix(), args.destination)
                 if args.file else pack(lock, args.store.absolute(), args.bundle.absolute()))
    else:
        # Trust the reviewed Git index, not an index supplied with downloaded parts.
        index = json.loads((args.manifest or contained(ROOT, lock['storage']['bundle_index'])).read_text())
        if args.action == 'restore':
            restore_bundle(lock, index, args.bundle.absolute(), args.store.absolute())
        else:
            verify_bundle(lock, index, args.bundle.absolute())
    print(json.dumps({'status': 'verified', 'action': args.action,
                      'model_digest': index['model_digest'],
                      'git_embedded_small_blobs': len(embedded_metadata(lock['model'])),
                      'parts': sum(len(e['parts']) for e in index['artifacts'])}))


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError) as error:
        print('bundle refused: ' + str(error), file=sys.stderr)
        sys.exit(1)
