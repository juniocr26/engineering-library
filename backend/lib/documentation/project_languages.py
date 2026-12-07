"""Deterministic implementation-language evidence, independent of project names."""
import hashlib
import io
import os
import tokenize
import json
from pathlib import PurePosixPath
import re
import sys
import subprocess

EXTENSIONS = {'.sh': 'Bash', '.py': 'Python', '.go': 'Go', '.rb': 'Ruby', '.js': 'JavaScript', '.jsx': 'JavaScript',
              '.mjs': 'JavaScript', '.cjs': 'JavaScript', '.ts': 'TypeScript', '.tsx': 'TypeScript',
              '.java': 'Java', '.rs': 'Rust', '.php': 'PHP', '.cs': 'C#', '.kt': 'Kotlin',
              '.kts': 'Kotlin', '.swift': 'Swift', '.c': 'C', '.h': 'C', '.cpp': 'C++', '.cc': 'C++', '.hh': 'C++', '.hpp': 'C++'}
EXCLUDED = {'node_modules', 'vendor', 'docs', 'agent', 'test', 'tests', 'spec', 'fixtures', 'dist',
            'build', 'target', 'coverage', '__pycache__', 'generated', 'migrations', '.git', '.next', '.venv',
            'venv', 'tmp', 'storage', 'log', 'logs', 'scripts', 'tools', 'config', 'infra', 'docker', 'bin', 'obj'}
MANIFESTS = {'go.mod': 'Go', 'Cargo.toml': 'Rust', 'Gemfile': 'Ruby', 'pyproject.toml': 'Python',
             'requirements.txt': 'Python', 'pom.xml': 'Java', 'composer.json': 'PHP', 'tsconfig.json': 'TypeScript',
             'build.gradle': 'Java', 'build.gradle.kts': 'Kotlin'}


def excluded_evidence_name(path):
    return bool(re.search(r'(?:[^/]*\.config\.[^/]+$|\.min\.|\.generated\.|\.g\.cs$|(?:^|/)(?:test_|.*[._](?:test|spec)\.))', path, re.I))


def generated_header(text):
    head = text[:2048]
    return bool(re.search(r'(?im)^\s*(?:#|//|/\*+|\*|<!--)\s*@generated\b', head) or
                re.search(r'(?im)^\s*(?:(?:#|//|/\*+|\*|<!--)\s*)?(?:code generated[^\n]*do not edit|(?:this (?:file|code|module)\s+(?:is|was)\s+)?automatically generated[^\n]*do not edit)\b', head))


def third_party_asset(path, text):
    if PurePosixPath(path).suffix.lower() not in {'.js', '.mjs', '.ts'}:
        return False
    header = text[:4096]
    return bool(re.search(r'(?i)(?:jquery|fullcalendar|datatables|inputmask|select2|sweetalert|socket\.io|bootstrap|moment\.js)', header)
                and re.search(r'(?i)(?:copyright|licensed|license|/\*!)', header))


def entry(path, text):
    p = PurePosixPath(path)
    if any(part in EXCLUDED or part.startswith('.') for part in p.parts[:-1]):
        return None
    if excluded_evidence_name(path) or p.name.lower().endswith('.d.ts'):
        return None
    if third_party_asset(path, text) or generated_header(text):
        return None
    if p.name in MANIFESTS:
        return {'path': path, 'language': MANIFESTS[p.name], 'weight': 768, 'role': 'dependency-or-build-manifest'}
    if p.suffix.lower() in ('.csproj', '.fsproj'):
        return {'path': path, 'language': 'C#' if p.suffix.lower() == '.csproj' else 'F#', 'weight': 768, 'role': 'dependency-or-build-manifest'}
    language = EXTENSIONS.get(p.suffix.lower())
    if not language:
        return None
    return {'path': path, 'language': language, 'role': 'implementation'}


def source_lines(text, language):
    if language == 'Python':
        try:
            tokens = tokenize.generate_tokens(io.StringIO(text).readline)
            lines = set()
            ignored = {tokenize.COMMENT, tokenize.NL, tokenize.NEWLINE, tokenize.INDENT,
                       tokenize.DEDENT, tokenize.ENDMARKER, tokenize.ENCODING}
            for token in tokens:
                if token.type not in ignored and token.string.strip():
                    lines.update(range(token.start[0], token.end[0] + 1))
            return len(lines)
        except (tokenize.TokenError, IndentationError):
            pass
    # Lexical approximation: preserve quoted strings while removing comments.
    pattern = r'("(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'|`(?:\\.|[^`\\])*`)|/\*.*?\*/|//[^\n]*'
    if language in {'Ruby', 'PHP', 'Python', 'Bash'}:
        pattern += r'|\#[^\n]*'
    cleaned = re.sub(pattern, lambda m: m[1] if m[1] else '\n' * m[0].count('\n'), text, flags=re.S)
    return sum(bool(line.strip()) for line in cleaned.splitlines())


def architecture(path, text, files):
    parent = PurePosixPath(path).parent
    language = EXTENSIONS.get(PurePosixPath(path).suffix)
    context = []
    for name, content in files.items():
        p = PurePosixPath(name)
        if p.name in {*MANIFESTS, 'package.json'} and (p.parent == parent or p.parent in parent.parents):
            context.append((p, content))
    dependencies = '\n'.join(content for _, content in context)
    backend = bool(re.search(r'(?:\.ListenAndServe\(|http\.Server|http\.HandleFunc|gin\.(?:Default|New)\(|actix_web|axum|springframework|SpringApplication|Rails\.application|Sinatra::Base|WebApplication\.CreateBuilder|FastAPI\(|Flask\(|django|express\(|createServer\(|app\.listen\(|Route::)', text))
    patterns = {'Ruby': r'rails|sinatra', 'PHP': r'laravel/framework', 'Python': r'fastapi|django|flask',
                'Rust': r'actix-web|axum', 'Java': r'spring-boot',
                'Go': r'gin-gonic|gofiber|labstack/echo|gorilla/mux',
                'JavaScript': r'"(?:express|fastify|socket.io|@nestjs/core)"\s*:',
                'TypeScript': r'"(?:express|fastify|@nestjs/core)"\s*:'}
    backend |= bool(re.search(patterns.get(language, r'(?!)'), dependencies, re.I))
    if language == 'Go':
        modules = [p.parent for p, _ in context if p.name == 'go.mod']
        module = max(modules, key=lambda p: len(p.parts), default=None)
        if module is not None:
            backend |= any(name.endswith('.go') and (module == PurePosixPath(name).parent or module in PurePosixPath(name).parents)
                           and re.search(r'\.ListenAndServe\(|http\.Server|http\.HandleFunc', content)
                           for name, content in files.items())
    frontend = language in {'JavaScript', 'TypeScript'} and bool(re.search(r'(?:[\'"]use client[\'"]|from [\'"]react|createRoot\(|@angular/|<template|from [\'"]vue|document\.(?:querySelector|getElementById|addEventListener))', text))
    frontend |= language in {'JavaScript', 'TypeScript'} and bool(re.search(r'"(?:next|react|vue|@angular/core)"\s*:', dependencies))
    if path.endswith('.blade.php'):
        return 'frontend', 1.0
    if backend and not frontend:
        return 'backend', 1.25
    if frontend and not backend:
        return 'frontend', 1.0
    return 'other', 1.0


def summarize(rows):
    totals, scores = {}, {}
    for row in rows:
        language = row['language']
        totals[language] = totals.get(language, 0) + row['source_lines']
        scores[language] = scores.get(language, 0) + row['source_lines'] * row['role_weight']
    raw = sorted(totals, key=lambda key: (-totals[key], key))
    ranked = sorted(scores, key=lambda key: (-scores[key], key))
    total = sum(totals.values())
    return {'language': ranked[0] if ranked else None, 'reliable': bool(total),
            'primary_language': raw[0] if raw else None,
            'representative_language': ranked[0] if ranked else None,
            'distribution': {key: round(value * 100 / total, 4) for key, value in totals.items()} if total else {},
            'source_lines': totals, 'scores': scores, 'backend_weight': 1.25,
            'evidence': rows, 'method': 'nonblank noncomment production source lines; lexical approximation v2',
            'exclusions': sorted(EXCLUDED),
            'limitations': 'Lexical approximation, not a compiler; docstrings and mixed templates count as container language; ambiguous roles use other at 1.0; ties use language name; third-party banner detection is heuristic. Source-only, no execution.',
            'exclusion_rules': ['generated headers', 'minified/config/declaration/test filenames', 'recognized third-party library banners', 'identical resources/public build copies'],
            'fallback': None if total else 'no-implementation-evidence'}


def detect(files):
    rows = []
    for path, text in sorted(files.items()):
        if path.startswith('public/') and files.get('resources/' + path.removeprefix('public/')) == text:
            continue
        row = entry(path, text)
        if not row or row['role'] == 'dependency-or-build-manifest':
            continue
        count = source_lines(text, row['language'])
        if not count:
            continue
        role, weight = architecture(path, text, files)
        rows.append({'path': path, 'language': row['language'], 'source_lines': count,
                     'role': role, 'role_weight': weight, 'sha256': hashlib.sha256(text.encode()).hexdigest()})
    return summarize(rows)


def inventory(root):
    files, omitted = {}, []
    root = os.path.realpath(root)
    for directory, dirs, names in os.walk(root, followlinks=False):
        dirs[:] = sorted(d for d in dirs if d not in EXCLUDED and not d.startswith('.') and not os.path.islink(os.path.join(directory, d)))
        for name in sorted(names):
            path = os.path.join(directory, name)
            if os.path.islink(path) or (PurePosixPath(name).suffix not in EXTENSIONS and name not in MANIFESTS and name != 'package.json'):
                continue
            relative = os.path.relpath(path, root)
            if os.path.getsize(path) > 1048576:
                omitted.append(relative)
                continue
            try:
                text = open(path, encoding='utf-8').read()
                if '\x00' not in text:
                    files[relative] = text
            except (UnicodeError, OSError):
                omitted.append(relative)
    result = detect(files)
    result['analyzer_sha256'] = hashlib.sha256(open(__file__, 'rb').read()).hexdigest()
    try:
        top = subprocess.check_output(['git', '-C', root, 'rev-parse', '--show-toplevel'], text=True, stderr=subprocess.DEVNULL).strip()
        result['source_revision'] = subprocess.check_output(['git', '-C', root, 'rev-parse', 'HEAD'], text=True, stderr=subprocess.DEVNULL).strip() if os.path.realpath(top) == root else None
    except (OSError, subprocess.CalledProcessError):
        result['source_revision'] = None
    result.update(scope='complete local safe implementation inventory; files over 1 MiB omitted', omitted=omitted)
    return result


if __name__ == '__main__':
    result = inventory(sys.argv[2]) if len(sys.argv) == 3 and sys.argv[1] == '--root' else detect(json.load(sys.stdin))
    print(json.dumps(result, ensure_ascii=False))
